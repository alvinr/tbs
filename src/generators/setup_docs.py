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
  4. Prints next steps

It leaves the site settings and menu (mkdocs.yml) and the home page (docs/project-summary.md) alone: both are edited directly.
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

# (file under docs/, short title)
# The sidebar menu itself is the nav: block of mkdocs.yml.
MD_FILES = [
    ("funding-proposal.md",              "Proposal"),
    ("project-cost-breakdown.md",        "Cost Breakdown"),
    ("cost-analysis-report.md",          "Cost Analysis"),
    ("tray-research.md",                 "Tray Material Research"),
    ("container-report.md",              "Container"),
    ("pinhole-optics-report.md",         "Optics Report"),
    ("lens-vs-pinhole-exposure.md",      "Lens vs Pinhole"),
    ("lens-options.md",                  "Lens Options"),
    ("container-transport-options.md",   "Transportation"),
    ("pinhole-report.md",                "Pinhole Report"),
    ("photosensitive-plane-options.md",  "Photosensitive Materials"),
    ("water-system-report.md",           "Processing System"),
    ("film-plane-mechanism-report.md",   "Film Plane Mechanism"),
    ("film-clamp-mechanism-report.md",   "Muslin Magnetic Mount"),
    ("pinhole-disc-holder-report.md",    "Pinhole Disc Holder"),
    ("chemistry-shopping-list.md",       "Chem Shopping List"),
    ("sensitizer-trials.md",             "Sensitizer Trials"),
    ("wash-water-classification.md",     "Wash-Water Classification"),
    ("chemistry-toxicology-report.md",   "Chemistry & Toxicology"),
    ("alternative-process.md",           "Alternative Process"),
    ("operating-manual.md",             "Operating Manual"),
    ("subject-composition-report.md",   "Subject Composition"),
    ("electrical-report.md",            "Electrical & Systems"),
    ("electrical-safety-report.md",     "Electrical Safety"),
    ("daily-consumption-report.md",          "Daily Consumption"),
    ("master-shopping-list.md",         "Master Shopping List"),
    ("licensing.md",                      "License"),
    ("light-trap-selection.md",           "Light Trap Selection"),
    ("engineering-diagrams.md",           "Engineering Diagrams"),
    ("distortion-renders.md",      "Film Plane Distortion"),
    ("equipment-layout-report.md",        "Equipment Layout"),
    ("component-dependency-map.md",       "Component Dependency Map"),
    ("component-dimension-audit.md",      "Component Dimension Audit"),
    ("weight-distribution-report.md",    "Weight Distribution"),
    ("chemistry-prep-shelves.md",         "Chemistry Prep Shelves"),
    ("fab-film-plane.md",                  "Film Plane — Fabrication"),
    ("fab-pinhole-disc-holder.md",         "Pinhole Disc Holder — Fabrication"),
    ("fab-hinged-panel.md",                "Hinged Panel — Fabrication"),
    ("fab-light-trap.md",                  "Light Trap — Fabrication"),
    ("fab-ibc-frame.md",                   "IBC Frame — Fabrication"),
    ("fab-walkway.md",                     "Walkway — Fabrication"),
    ("fab-tray-spray-bar.md",              "Tray & Spray Bar — Fabrication"),
    ("fab-plumbing.md",                    "Plumbing — Fabrication"),
    ("fab-electrical.md",                  "Electrical — Fabrication"),
    ("fab-ventilation.md",                 "Ventilation — Fabrication"),
    ("fab-prep-shelves.md",                "Prep Shelves — Fabrication"),
    ("plywood-cut-sheets.md",             "Plywood Cut Sheets"),
    ("processing-tray-and-spray-bar.md",  "Processing Tray & Spray Bar"),
    ("hinged-panel-report.md",            "Hinged Light-Trap Panel"),
    ("ibc-stacking-report.md",            "IBC Stacking System"),
    ("ventilation-report.md",             "Ventilation & Cooling"),
    ("walkway-report.md",                 "Walkway"),
    ("process-comparison.md",            "Process Comparison (alt processes)"),
    ("plumbing-report.md",              "Plumbing"),
    ("walkway-routing-sections.md",     "Walkway Pipe Routing"),
    ("all-diagrams.md",                   "All Diagrams"),
    ("construction-report.md",            "Construction Sequence"),
    ("build-checkpoints.md",              "Build Checkpoints"),
    ("mini-tbs/mini-tbs.md",          "Mini-TBS"),
    ("mini-tbs/mini-tbs-shopping-list.md","Mini-TBS Shopping List"),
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
    "pinhole-disc-holder-sheet4.png",
    "pinhole-disc-holder-sheet5.png",
    "pinhole-disc-holder-sheet6.png",
    "pinhole-disc-holder-sheet7.png",
    "electrical-sheet1.png",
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
    print("\n[1/4] Checking Python dependencies...")
    for pkg in ("mkdocs", "mkdocs-material"):
        if check_package(pkg):
            print(f"  {pkg} already installed — OK")
        else:
            print(f"  Installing {pkg}...")
            pip_install(pkg)
            print(f"  {pkg} installed.")

    # 2. Create directory structure
    print("\n[2/4] Creating published/ directory structure...")
    DOCS_DIR.mkdir(exist_ok=True)
    ASSETS_DIR.mkdir(exist_ok=True)
    print(f"  {DOCS_DIR}")
    print(f"  {ASSETS_DIR}")

    # 3. Copy markdown files
    print("\n[3/4] Copying markdown files...")
    for src_name, _title in MD_FILES:
        src = PROJECT_ROOT / "docs" / src_name
        dst = DOCS_DIR / src_name
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {src_name} → published/{dst.relative_to(DOCS_DIR)}")
        else:
            print(f"  WARNING: {src_name} not found — skipping")

    # 4. Copy image assets
    print("\n[4/4] Copying image assets...")
    for img_name in ASSET_IMAGE_FILES + DIAG_IMAGE_FILES:
        src = PROJECT_ROOT / "docs" / "assets" / img_name
        if src.exists():
            shutil.copy2(src, ASSETS_DIR / img_name)
            print(f"  docs/assets/{img_name} → published/assets/{img_name}")
        else:
            print(f"  WARNING: docs/assets/{img_name} not found — skipping")

    # Done
    print("\n" + "=" * 60)
    print("  Setup complete.")
    print("=" * 60)
    print("""
Next steps:

  Preview locally (hot-reload):  bash scripts/publish.sh --local
  Build only:                    bash scripts/publish.sh --build
  Deploy, from the main folder:  bash scripts/publish.sh
""")


if __name__ == "__main__":
    main()
