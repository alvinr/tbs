#!/usr/bin/env bash
# publish.sh — Sync docs and redeploy to GitHub Pages.
#
# Usage:
#   bash scripts/publish.sh            # sync + deploy
#   bash scripts/publish.sh --local    # sync + serve locally only (no deploy)
#   bash scripts/publish.sh --build    # sync + build to site/ only (no deploy)
#
# Run from the project root (same directory as mkdocs.yml).
# Requires: mkdocs, mkdocs-material (pip install -r requirements.txt). Creates published/ when it is missing.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # repo root (this script lives in scripts/)
DOCS_DIR="$SCRIPT_DIR/published"
ASSETS_DIR="$DOCS_DIR/assets"

MODE="deploy"
if [[ "${1:-}" == "--local" ]]; then MODE="local"; fi
if [[ "${1:-}" == "--build" ]]; then MODE="build"; fi

# Deploy only a clean main: the site is built from this working tree, so a deploy from any other branch
# (or with uncommitted edits) would put unmerged work live.
if [[ "$MODE" == "deploy" ]] && git -C "$SCRIPT_DIR" rev-parse --git-dir &>/dev/null; then
    DEPLOY_BRANCH="$(git -C "$SCRIPT_DIR" branch --show-current)"
    if [[ "$DEPLOY_BRANCH" != "main" ]]; then
        echo "REFUSING to deploy from '${DEPLOY_BRANCH:-detached HEAD}': deploy from the main folder ($(git -C "$SCRIPT_DIR" worktree list | awk '/\[main\]/{print $1}'))." >&2
        echo "    --local / --build work on any branch." >&2
        exit 1
    fi
    if [[ -n "$(git -C "$SCRIPT_DIR" status --porcelain --untracked-files=no)" ]]; then
        echo "REFUSING to deploy: main has uncommitted changes — commit or stash them first." >&2
        exit 1
    fi
fi

# ── Colours ──────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
info()    { echo -e "${GREEN}[+]${NC} $*"; }
warn()    { echo -e "${YELLOW}[!]${NC} $*"; }
error()   { echo -e "${RED}[✗]${NC} $*"; exit 1; }

# ── Preflight checks ─────────────────────────────────────────────────────────
info "Preflight checks..."

if ! python3 -m mkdocs --version &>/dev/null; then
    error "mkdocs not found. Run: pip install -r requirements.txt (with the .venv activated)"
fi

if [[ ! -f "$SCRIPT_DIR/mkdocs.yml" ]]; then
    error "mkdocs.yml not found. It is tracked in git: restore it with git checkout -- mkdocs.yml"
fi

mkdir -p "$DOCS_DIR"

# ── Publish gate: the 3D models on the site are current, and every page's viewer opens one that exists. Reads the
#    hashes packed in docs/models3d/*.bin, so it needs neither SketchUp nor build123d. ──
if ! python3 "$SCRIPT_DIR/src/generators/lint.py" --verify-web; then
    if [[ "$MODE" == "deploy" ]]; then
        error "3D models out of date (above) — rebuild with src/cad/viewer.py <model> --site and commit, then re-run."
    fi
    warn "3D models out of date (above) — a deploy would stop here."
fi

# ── Sync markdown files ───────────────────────────────────────────────────────
info "Syncing markdown files to published/..."

MD_FILES=(
    "container-report.md"
    "pinhole-optics-report.md"
    "subject-composition-report.md"
    "lens-options.md"
    "lens-vs-pinhole-exposure.md"
    "photosensitive-plane-options.md"
    "chemistry-shopping-list.md"
    "sensitizer-trials.md"
    "container-transport-options.md"
    "water-system-report.md"
    "wash-water-classification.md"
    "chemistry-toxicology-report.md"
    "alternative-process.md"
    "film-plane-mechanism-report.md"
    "film-clamp-mechanism-report.md"
    "project-cost-breakdown.md"
    "cost-analysis-report.md"
    "tray-research.md"
    "pinhole-report.md"
    "pinhole-disc-holder-report.md"
    "funding-proposal.md"
    "operating-manual.md"
    "electrical-report.md"
    "electrical-safety-report.md"
    "daily-consumption-report.md"
    "master-shopping-list.md"
    "licensing.md"
    "light-trap-selection.md"
    "engineering-diagrams.md"
    "distortion-renders.md"
    "equipment-layout-report.md"
    "component-dependency-map.md"
    "component-dimension-audit.md"
    "weight-distribution-report.md"
    "chemistry-prep-shelves.md"
    "fab-film-plane.md"
    "fab-pinhole-disc-holder.md"
    "fab-hinged-panel.md"
    "fab-light-trap.md"
    "fab-ibc-frame.md"
    "fab-walkway.md"
    "fab-tray-spray-bar.md"
    "fab-plumbing.md"
    "fab-electrical.md"
    "fab-ventilation.md"
    "fab-prep-shelves.md"
    "plywood-cut-sheets.md"
    "processing-tray-and-spray-bar.md"
    "hinged-panel-report.md"
    "walkway-report.md"
    "process-comparison.md"
    "plumbing-report.md"
    "walkway-routing-sections.md"
    "ibc-stacking-report.md"
    "ventilation-report.md"
    "all-diagrams.md"
    "construction-report.md"
    "build-checkpoints.md"
    "mini-tbs/mini-tbs.md"
    "mini-tbs/mini-tbs-shopping-list.md"
)

# ── Home page: sync project-summary.md → docs/index.md ───────────────────────
info "Syncing home page (project-summary.md → published/index.md)..."
SUMMARY_SRC="$SCRIPT_DIR/docs/project-summary.md"
INDEX_DST="$DOCS_DIR/index.md"
if [[ ! -f "$SUMMARY_SRC" ]]; then
    warn "project-summary.md not found — home page not updated"
elif [[ ! -f "$INDEX_DST" ]] || [[ "$SUMMARY_SRC" -nt "$INDEX_DST" ]]; then
    cp "$SUMMARY_SRC" "$INDEX_DST"
    echo "    updated: published/index.md"
fi

mkdir -p "$DOCS_DIR/mini-tbs"

# ── Custom domain: carry CNAME into the build so gh-deploy --force keeps it ───
# (mkdocs copies docs_dir static files verbatim; without this, --force wipes the
#  gh-pages CNAME on every deploy and the custom domain is lost.)
if [[ -f "$SCRIPT_DIR/CNAME" ]]; then
    cp "$SCRIPT_DIR/CNAME" "$DOCS_DIR/CNAME"
    echo "    custom domain: published/CNAME ($(cat "$SCRIPT_DIR/CNAME"))"
fi

CHANGED=0
for f in "${MD_FILES[@]}"; do
    src="$SCRIPT_DIR/docs/$f"
    dst="$DOCS_DIR/$f"
    if [[ ! -f "$src" ]]; then
        warn "$f not found in project root — skipping"
        continue
    fi
    # Copy only if source is newer or destination doesn't exist
    if [[ ! -f "$dst" ]] || [[ "$src" -nt "$dst" ]]; then
        cp "$src" "$dst"
        echo "    updated: $f"
        CHANGED=$((CHANGED + 1))
    fi
done

# ── Prune orphaned docs: drop published/*.md no longer listed in MD_FILES ──────
# publish.sh only ever COPIES MD_FILES into published/; without this a retired or
# renamed doc lingers there and mkdocs builds it as an unlisted (orphan) page that
# stays reachable by URL. index.md is the generated home page, so it is kept.
KEEP_LIST="index.md"
for f in "${MD_FILES[@]}"; do KEEP_LIST="$KEEP_LIST"$'\n'"$f"; done
while IFS= read -r existing; do
    rel="${existing#"$DOCS_DIR"/}"
    if ! grep -qxF -- "$rel" <<<"$KEEP_LIST"; then
        rm -f "$existing"
        echo "    pruned (retired — not in MD_FILES): $rel"
        CHANGED=$((CHANGED + 1))
    fi
done < <(find "$DOCS_DIR" -name '*.md' -type f)

# ── Write the tablesort init (makes every doc table click-sortable) ───────────
mkdir -p "$DOCS_DIR/javascripts"
cat > "$DOCS_DIR/javascripts/tablesort.js" <<'JS'
// Make every plain markdown table click-sortable (Material instant-loading aware), with
// money-aware numeric sorting so the BOM "Est. cost" / "Qty" columns sort by value, not as text
// (otherwise "$1,170" lands before "$30"). A money/number cell sorts by its first number; a range
// like "$30–$50" sorts by its low value.
if (window.Tablesort) {
  Tablesort.extend("money",
    function (item) { return /^\s*[~$]?\s*-?[\d,]+/.test(item); },
    function (a, b) {
      function num(s) {
        var m = String(s).replace(/,/g, "").match(/-?\d+(\.\d+)?/);
        return m ? parseFloat(m[0]) : 0;
      }
      return num(a) - num(b);
    });
}
// A total / subtotal row is a footer, not data — move it to <tfoot> so tablesort (which only ever
// sorts <tbody> rows) leaves it pinned at the bottom instead of shuffling it into the sort. Detect it
// by CONTENT, not formatting: the BOM total rows have every middle column (Qty/Supplier/Systems) blank;
// the summary/scenario total rows fill every column but are labelled "total" in the first cell.
function isFooterRow(row) {
  var c = row.cells, n = c.length;
  if (!n) return false;
  if (n >= 3) {
    var middleBlank = true;
    for (var i = 1; i < n - 1 && middleBlank; i++) middleBlank = c[i].textContent.trim() === "";
    if (middleBlank) return true;
  }
  return /total/i.test(c[0].textContent);   // "...total" / "...subtotal" / "TOTAL"
}
// System filter: a `?system=<a>,<b>,…` query param (how a report's parts section deep-links in, and
// what the on-page chip bar reads/writes) shows only the BOM rows whose "Systems" column names ANY of
// the selected systems (OR), collapsing the type sections it empties. The chip bar is built from the
// systems actually present in the tables (no hardcoded list), so it never drifts; toggling a chip
// rewrites the param via replaceState (no reload, still shareable) and re-applies. Tables without a
// Systems column (summary, suppliers) are left untouched. Runs on every instant-loading navigation.
function sysTokens(s) { return s.toLowerCase().split(/[^a-z0-9-]+/).filter(Boolean); }
function activeSystems() { return sysTokens(new URLSearchParams(location.search).get("system") || ""); }
function bomSysCol(table) {   // index of the "Systems" column, or -1 if this isn't a by-system BOM table
  var head = table.tHead && table.tHead.rows[0];
  if (!head || !table.tBodies[0]) return -1;
  for (var i = 0; i < head.cells.length; i++)
    if (head.cells[i].textContent.trim().toLowerCase() === "systems") return i;
  return -1;
}
function setSystems(list) {
  history.replaceState(null, "", location.pathname + (list.length ? "?system=" + list.join(",") : ""));
  applySystemFilter();
}
function applySystemFilter() {
  var active = activeSystems(), set = {};
  active.forEach(function (s) { set[s] = 1; });
  document.querySelectorAll("article table:not([class])").forEach(function (table) {
    var sysCol = bomSysCol(table);
    if (sysCol < 0) return;   // not a by-system BOM table — leave it alone
    var shown = 0;
    Array.prototype.forEach.call(table.tBodies[0].rows, function (row) {
      var cell = row.cells[sysCol];
      var show = !active.length || (cell && sysTokens(cell.textContent).some(function (t) { return set[t]; }));
      row.style.display = show ? "" : "none";
      if (show) shown++;
    });
    var collapse = active.length > 0 && shown === 0;
    var block = table.closest(".md-typeset__scrollwrap") || table;   // Material wraps each data table at runtime; hide the wrapper so no empty margin box is left
    block.style.display = collapse ? "none" : "";
    var heading = block.previousElementSibling;   // the ### type heading for this section
    if (heading && /^H[1-6]$/.test(heading.tagName)) heading.style.display = collapse ? "none" : "";
  });
  buildFilterBar(active);
}
function buildFilterBar(active) {
  var old = document.getElementById("system-filter-bar");
  if (old) old.remove();
  var found = {}, firstTable = null;
  document.querySelectorAll("article table:not([class])").forEach(function (table) {
    var sysCol = bomSysCol(table);
    if (sysCol < 0) return;
    if (!firstTable) firstTable = table;
    Array.prototype.forEach.call(table.tBodies[0].rows, function (row) {
      var cell = row.cells[sysCol];
      if (cell) sysTokens(cell.textContent).forEach(function (t) { found[t] = 1; });
    });
  });
  var systems = Object.keys(found).sort();
  if (!systems.length || !firstTable) return;
  var set = {};
  active.forEach(function (s) { set[s] = 1; });
  var bar = document.createElement("div");
  bar.id = "system-filter-bar";
  bar.style.cssText = "margin:0 0 1rem;padding:.6rem .75rem;border-left:4px solid var(--md-accent-fg-color,#2960A0);" +
    "background:var(--md-code-bg-color,#f5f5f5);border-radius:.1rem;font-size:.8rem;display:flex;flex-wrap:wrap;gap:.35rem;align-items:center;";
  var label = document.createElement("span");
  label.textContent = "Filter by system:";
  label.style.cssText = "font-weight:600;margin-right:.25rem;";
  bar.appendChild(label);
  systems.forEach(function (s) {
    var on = !!set[s];
    var chip = document.createElement("button");
    chip.type = "button";
    chip.textContent = s;
    chip.setAttribute("aria-pressed", on ? "true" : "false");
    chip.style.cssText = "cursor:pointer;border-radius:1rem;padding:.15rem .6rem;font-size:.75rem;line-height:1.4;" +
      "border:1px solid var(--md-accent-fg-color,#2960A0);" +
      (on ? "background:var(--md-accent-fg-color,#2960A0);color:#fff;" : "background:transparent;color:var(--md-accent-fg-color,#2960A0);");
    chip.addEventListener("click", function () {
      var next = activeSystems().filter(function (x) { return x !== s; });
      if (!on) next.push(s);
      setSystems(next);
    });
    bar.appendChild(chip);
  });
  if (active.length) {
    var clear = document.createElement("button");
    clear.type = "button";
    clear.textContent = "Show all";
    clear.style.cssText = "cursor:pointer;margin-left:.25rem;border:none;background:none;text-decoration:underline;" +
      "color:var(--md-accent-fg-color,#2960A0);font-size:.75rem;";
    clear.addEventListener("click", function () { setSystems([]); });
    bar.appendChild(clear);
  }
  var block = firstTable.closest(".md-typeset__scrollwrap") || firstTable;
  var heading = block.previousElementSibling;
  var anchor = (heading && /^H[1-6]$/.test(heading.tagName)) ? heading : block;   // sit just above the first type section
  anchor.parentNode.insertBefore(bar, anchor);
}
document$.subscribe(function () {
  document.querySelectorAll("article table:not([class])").forEach(function (table) {
    var tbody = table.tBodies[0];
    if (tbody) {
      Array.prototype.slice.call(tbody.rows).forEach(function (row) {
        if (isFooterRow(row)) (table.tFoot || table.createTFoot()).appendChild(row);
      });
    }
    if (!table.dataset.sortInit) { table.dataset.sortInit = "1"; new Tablesort(table); }
  });
  applySystemFilter();
});
JS

# ── Sync image assets ─────────────────────────────────────────────────────────
info "Syncing image assets to published/assets/..."

mkdir -p "$ASSETS_DIR"

# Static images (logo / favicon) — live in docs/assets/ alongside the generated diagrams.
ASSET_FILES=(
    "logo-final.png"
    "favicon.png"
)

for f in "${ASSET_FILES[@]}"; do
    src="$SCRIPT_DIR/docs/assets/$f"
    dst="$ASSETS_DIR/$f"
    if [[ ! -f "$src" ]]; then
        warn "assets/$f not found — skipping"
        continue
    fi
    if [[ ! -f "$dst" ]] || [[ "$src" -nt "$dst" ]]; then
        cp "$src" "$dst"
        echo "    updated: assets/$f"
        CHANGED=$((CHANGED + 1))
    fi
done

# Generated diagram images (all live in docs/assets/)
DIAG_FILES=(
    "portrait-camera-schematic.png"
    "portrait-scale-comparison.png"
    "water-system-sheet1.png"
    "water-system-sheet2.png"
    "film-plane-e1.png"
    "film-plane-e3.png"
    "film-plane-e5.png"
    "film-plane-e7.png"
    "film-plane-e4.png"
    "film-plane-e9.png"
    "film-plane-muslin-magnet-layout.png"
    "film-plane-e2.png"
    "film-plane-e6.png"
    "film-plane-e10.png"
    "film-plane-e8.png"
    "film-plane-f1.png"
    "film-plane-f2.png"
    "film-plane-f3.png"
    "film-plane-f4.png"
    "film-plane-f5.png"
    "film-plane-f6.png"
    "film-plane-f7.png"
    "film-plane-f8.png"
    "film-plane-f9.png"
    "film-plane-f10.png"
    "film-plane-f11.png"
    "film-plane-f12.png"
    "film-joint-options.png"
    "film-joint-study-gimbal.png"
    "film-joint-study-ujoint.png"
    "film-plane-distortion-r0.png"
    "film-plane-distortion-r1.png"
    "film-plane-distortion-r2.png"
    "film-plane-distortion-r3.png"
    "film-plane-distortion-r4.png"
    "film-plane-distortion-r5.png"
    "film-plane-distortion-r6.png"
    "film-plane-distortion-summary.png"
    "pinhole-disc-holder-sheet1.png"
    "pinhole-disc-holder-sheet2.png"
    "pinhole-disc-holder-sheet3.png"
    "pinhole-disc-holder-sheet4.png"
    "pinhole-disc-holder-sheet5.png"
    "pinhole-disc-holder-sheet6.png"
    "pinhole-disc-holder-sheet7.png"
    "electrical-sheet1.png"
    "electrical-sheet2.png"
    "electrical-sheet3.png"
    "electrical-sheet4.png"
    "electrical-sheet5.png"
    "electrical-sheet6.png"
    "electrical-sheet7.png"
    "electrical-sheet8.png"
    "electrical-sheet9.png"
    "electrical-sheet10.png"
    "electrical-sheet11.png"
    "electrical-sheet12.png"
    "electrical-sheet13.png"
    "electrical-sheet14.png"
    "ventilation-sheet1.png"
    "ventilation-sheet2.png"
    "ventilation-sheet3.png"
    "ventilation-sheet4.png"
    "ventilation-sheet5.png"
    "ventilation-sheet6.png"
    "ventilation-sheet7.png"
    "lighttrap-sheet1.png"
    "lighttrap-sheet2.png"
    "lighttrap-sheet3.png"
    "lighttrap-sheet4.png"
    "lighttrap-sheet5.png"
    "lighttrap-sheet6.png"
    "lighttrap-sheet7.png"
    "lighttrap-sheet8.png"
    "lighttrap-sheet9.png"
    "lighttrap-sheet10.png"
    "lighttrap-sheet11.png"
    "lighttrap-sheet12.png"
    "lighttrap-sheet13.png"
    "lighttrap-sheet14.png"
    "hingepanel-sheet1.png"
    "hingepanel-sheet2.png"
    "hingepanel-sheet3.png"
    "hingepanel-sheet4.png"
    "hingepanel-sheet5.png"
    "hingepanel-sheet6.png"
    "hingepanel-sheet7.png"
    "hingepanel-sheet8.png"
    "hingepanel-sheet9.png"
    "hingepanel-sheet10.png"
    "hingepanel-sheet11.png"
    "hingepanel-sheet12.png"
    "hingepanel-sheet13.png"
    "hingepanel-sheet14.png"
    "hingepanel-sheet15.png"
    "hingepanel-sheet16.png"
    "hingepanel-sheet17.png"
    "hingepanel-sheet18.png"
    "hingepanel-sheet19.png"
    "hingepanel-sheet20.png"
    "hingepanel-sheet21.png"
    "hingepanel-sheet22.png"
    "hingepanel-sheet23.png"
    "container-floorplan.png"
    "assembly-overview.png"
    "assembly-overview-fp.png"
    "assembly-overview-plan.png"
    "assembly-fab-sheet1.png"
    "assembly-fab-sheet2.png"
    "line-of-sight.png"
    "image-coverage.png"
    "walkway-sheet1.png"
    "grp-cutplan.png"
    "walkway-sheet2.png"
    "walkway-sheet3.png"
    "walkway-sheet4.png"
    "walkway-sheet5.png"
    "walkway-sheet6.png"
    "walkway-sheet7.png"
    "walkway-sheet8.png"
    "walkway-sheet9.png"
    "walkway-sheet10.png"
    "walkway-sheet11.png"
    "walkway-sheet12.png"
    "ibc-stacking-sheet1.png"
    "ibc-stacking-sheet2.png"
    "ibc-stacking-sheet3.png"
    "ibc-stacking-sheet4.png"
    "ibc-stacking-sheet5.png"
    "ibc-stacking-sheet6.png"
    "ibc-stacking-sheet7.png"
    "floor-anchor-map.png"
    "ibc-frame-sheet1.png"
    "ibc-frame-sheet2.png"
    "ibc-frame-sheet3.png"
    "ibc-frame-sheet4.png"
    "ibc-frame-sheet5.png"
    "ibc-frame-sheet6.png"
    "ibc-frame-sheet7.png"
    "ibc-frame-sheet8.png"
    "ibc-frame-sheet9.png"
    "ibc-frame-load-case.png"
    "ibc-plate-schedule-sheet1.png"
    "ibc-plate-schedule-sheet2.png"
    "ibc-plate-schedule-sheet3.png"
    "water-system-sheet3.png"
    "water-system-sheet4.png"
    "mini-tbs-sheet1.png"
    "weight-analysis-sheet1.png"
    "weight-analysis-sheet2.png"
    "weight-analysis-sheet3.png"
    "weight-analysis-sheet4.png"
    "weight-analysis-sheet5.png"
    "shelf-sheet1.png"
    "shelf-sheet2.png"
    "shelf-sheet3.png"
    "shelf-sheet4.png"
    "shelf-sheet5.png"
    "plywood-cutsheets-sheet1.png"
    "plywood-cutsheets-sheet2.png"
    "plywood-cutsheets-sheet3.png"
    "pinhole-wall-elevation.png"
    "panel-layout.png"
    "support-detail-sheet1.png"
    "support-detail-sheet2.png"
    "support-detail-sheet3.png"
    "support-detail-sheet4.png"
    "support-detail-sheet5.png"
    "pinhole-panel.png"
    "panel-spine-view-a.png"
    "panel-spine-view-b.png"
    "walkway-sections-sheet1.png"
    "walkway-sections-sheet2.png"
    "walkway-sections-sheet3.png"
    "walkway-sections-sheet4.png"
    "walkway-sections-sheet5.png"
    "walkway-sections-sheet6.png"
    "spray-bar-sheet1.png"
    "spray-bar-sheet2.png"
    "spray-bar-sheet3.png"
    "spray-bar-sheet4.png"
    "spray-bar-sheet5.png"
    "spray-bar-sheet6.png"
    "spray-bar-sheet7.png"
    "spray-bar-sheet8.png"
    "spray-bar-sheet9.png"
    "spray-bar-sheet10.png"
    "spray-bar-sheet11.png"
    "spray-bar-sheet12.png"
    "spray-bar-sheet13.png"
    "spray-bar-sheet14.png"
    "tray-research-sheet1.png"
    "tray-research-sheet2.png"
    "tray-slope-sheet1.png"
    "tray-slope-sheet2.png"
    "tray-slope-sheet3.png"
    "tray-slope-sheet4.png"
)

for f in "${DIAG_FILES[@]}"; do
    src="$SCRIPT_DIR/docs/assets/$f"
    dst="$ASSETS_DIR/$f"
    if [[ ! -f "$src" ]]; then
        warn "docs/assets/$f not found — skipping"
        continue
    fi
    if [[ ! -f "$dst" ]] || [[ "$src" -nt "$dst" ]]; then
        cp "$src" "$dst"
        echo "    updated: docs/assets/$f"
        CHANGED=$((CHANGED + 1))
    fi
done

# Self-hosted 3D viewer + models (viewer.py --site writes docs/models3d/)
if [[ -d "$SCRIPT_DIR/docs/models3d" ]]; then
    mkdir -p "$DOCS_DIR/models3d"
    cp "$SCRIPT_DIR"/docs/models3d/* "$DOCS_DIR/models3d/"
fi

if [[ $CHANGED -eq 0 ]]; then
    info "No files changed since last sync."
else
    info "$CHANGED file(s) updated."
fi

# ── Hosted brochure PDFs: classroom booklet + short project brochure ──────────
# Build the TBS-002 booklet straight into published/assets/ BEFORE the site build,
# so the "Printable Instructions" links (Educational Program nav + the TBS-002 page)
# resolve to a downloadable PDF. Must precede the build so mkdocs copies it into the
# deployed site. Also clear any stale local TBS-001 prospectus so the 48MB file (built
# after the build, below) is never swept into the deployed site on the next run.
rm -f "$ASSETS_DIR/tbs-brochure.pdf"
if python3 -c "import fpdf, markdown, yaml" 2>/dev/null; then
    info "Generating TBS-002 classroom brochure (hosted for download)..."
    if python3 "${SCRIPT_DIR}/src/generators/generate_brochure.py" --edition tbs002; then
        info "PDF -> published/assets/tbs-002-brochure.pdf"
    else
        warn "TBS-002 brochure generation failed -- Printable Instructions link will 404"
    fi
else
    warn "fpdf2 / markdown / pyyaml not installed -- TBS-002 brochure not staged (link will 404)"
fi

# The short project brochure (the proposal edition), linked from Home and the Proposal page. It fails when it
# passes its page or size limit; a deploy then stops here, before anything is public.
rm -f "$ASSETS_DIR/tbs-proposal-brochure.pdf"
info "Generating the short project brochure (hosted for download)..."
if python3 "${SCRIPT_DIR}/src/generators/generate_brochure.py" --edition proposal; then
    info "PDF -> published/assets/tbs-proposal-brochure.pdf"
elif [[ "$MODE" == "deploy" ]]; then
    echo "error: the short project brochure did not build — nothing deployed" >&2
    exit 1
else
    warn "Short project brochure generation failed -- its download links will 404"
fi

# ── Build / deploy ────────────────────────────────────────────────────────────
cd "$SCRIPT_DIR"

case "$MODE" in
    local)
        info "Starting local preview server..."
        echo ""
        echo "  Open: http://127.0.0.1:8000"
        echo "  Hot-reload is active — edits to root .md files auto-sync to published/."
        echo "  Press Ctrl-C to stop."
        echo ""
        # Background loop: re-sync docs/ .md and docs/assets/ images → published/ every 2 seconds.
        # Uses rsync --update so only changed files trigger mkdocs hot-reload.
        (
            while true; do
                for f in "${MD_FILES[@]}"; do
                    [[ -f "$SCRIPT_DIR/docs/$f" ]] && rsync -q --update "$SCRIPT_DIR/docs/$f" "$DOCS_DIR/$f" 2>/dev/null || true
                done
                [[ -f "$SUMMARY_SRC" ]] && rsync -q --update "$SUMMARY_SRC" "$INDEX_DST" 2>/dev/null || true
                for f in "${DIAG_FILES[@]}"; do
                    [[ -f "$SCRIPT_DIR/docs/assets/$f" ]] && rsync -q --update "$SCRIPT_DIR/docs/assets/$f" "$ASSETS_DIR/$(basename "$f")" 2>/dev/null || true
                done
                sleep 2
            done
        ) &
        SYNC_PID=$!
        trap "kill $SYNC_PID 2>/dev/null" EXIT
        python3 -m mkdocs serve
        ;;
    build)
        info "Building static site..."
        python3 -m mkdocs build --clean
        info "Built to: $SCRIPT_DIR/site/"
        echo ""
        echo "  Open site/index.html in a browser to preview."
        ;;
    deploy)
        # Check we're in a git repo with a remote before attempting deploy
        if ! git -C "$SCRIPT_DIR" rev-parse --git-dir &>/dev/null; then
            warn "Not a git repository. Falling back to --build mode."
            warn "To deploy to GitHub Pages, initialize a git repo and add a remote:"
            warn "  git init && git remote add origin https://github.com/you/tbs.git"
            python3 -m mkdocs build --clean
            info "Built to: $SCRIPT_DIR/site/"
        else
            REMOTE=$(git -C "$SCRIPT_DIR" remote get-url origin 2>/dev/null || echo "")
            if [[ -z "$REMOTE" ]]; then
                warn "No git remote 'origin' set. Falling back to --build mode."
                python3 -m mkdocs build --clean
                info "Built to: $SCRIPT_DIR/site/"
            else
                info "Deploying to GitHub Pages (gh-pages branch)..."
                python3 -m mkdocs gh-deploy --clean --force
                info "Deployed. Site will be live within ~60 seconds at your SITE_URL."
            fi
        fi
        ;;
esac

# -- Generate the TBS-001 brochure PDF ----------------------------------------
# (The TBS-002 classroom booklet and the short project brochure are built + staged
# for download before the site build, above.) The TBS-001 prospectus is a local artifact only, not hosted — it
# is generated AFTER the build into published/assets/ (gitignored) so it never
# reaches the deployed site; the pre-build `rm` above clears the prior run's copy.
if [[ "$MODE" != "local" ]]; then
    if python3 -c "import fpdf, markdown, yaml" 2>/dev/null; then
        info "Generating TBS-001 brochure PDF..."
        if python3 "${SCRIPT_DIR}/src/generators/generate_brochure.py"; then
            info "PDF -> published/assets/tbs-brochure.pdf (TBS-001, local only)"
        else
            warn "PDF generation failed (TBS-001) -- check src/generators/generate_brochure.py output above"
        fi
    else
        warn "fpdf2 / markdown / pyyaml not installed -- skipping PDF generation"
        warn "  Install: python3 -m pip install --user fpdf2 markdown pyyaml"
    fi
fi

# Note: the 3D models on the pages are docs/models3d/*.bin, built from src/cad with
#   python src/cad/viewer.py <model> --out DIR --bundle three-bundle.js --site   (needs build123d; docs/research.md, Run it)
# and committed. This script only checks and copies them.
