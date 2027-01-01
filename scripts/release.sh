#!/usr/bin/env bash
# release.sh — cut a versioned release for TBS-001.
#
# THE GATE: refuses to run if RELEASE.md's [Unreleased] section is empty, so no release
# ever ships without a changelog entry.
#
#   bash scripts/release.sh 0.2
#
# Steps: verify [Unreleased] has content and the short brochure builds -> promote it to "## [X.Y] — <date>" (leaving a
# fresh empty [Unreleased]) -> commit RELEASE.md -> tag X.Y -> push -> gh release create X.Y.
#
# The confirmation prompt is shown ONLY for an interactive terminal. A non-interactive
# invocation (a pipe, CI, or a tool shell with no TTY) proceeds automatically, as does
# RELEASE_ASSUME_YES=1. The [Unreleased]/tag/unused-import gates are the real guardrails.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # repo root (this script lives in scripts/)
cd "$SCRIPT_DIR"

VERSION="${1:-}"
if [[ -z "$VERSION" ]]; then
    echo "usage: bash scripts/release.sh <version>    e.g.  bash scripts/release.sh 0.2" >&2
    exit 1
fi
RL="RELEASE.md"
[[ -f "$RL" ]] || { echo "error: $RL not found" >&2; exit 1; }

# ── GATE: release only from a clean main (it commits, tags, pushes and deploys) ─
if [[ "$(git branch --show-current)" != "main" ]]; then
    echo "error: release from the main folder ($(git worktree list | awk '/\[main\]/{print $1}')), not '$(git branch --show-current)'" >&2
    exit 1
fi
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
    echo "error: main has uncommitted changes — commit or stash them before a release" >&2
    exit 1
fi

if git rev-parse -q --verify "refs/tags/$VERSION" >/dev/null 2>&1; then
    echo "error: tag '$VERSION' already exists" >&2; exit 1
fi

# ── GATE: no unused imports (code hygiene must not drift back in) ─────────────
if ! python3 src/generators/check_unused_imports.py >/dev/null 2>&1; then
    echo "GATE FAILED — unused imports present. Run to fix:" >&2
    echo "    python3 src/generators/check_unused_imports.py --fix" >&2
    python3 src/generators/check_unused_imports.py >&2 || true
    exit 1
fi

# ── GATE: the [Unreleased] section must carry real content ────────────────────
unreleased="$(awk '/^## \[Unreleased\]/{f=1; next} f && /^## /{exit} f{print}' "$RL" \
    | sed '/^[[:space:]]*$/d; /^_.*_[[:space:]]*$/d; /^### /d')"   # drop blank lines, italic placeholders + branch sub-headings
if [[ -z "$unreleased" ]]; then
    echo "GATE FAILED — RELEASE.md [Unreleased] is empty; nothing to release." >&2
    echo "Add a bullet per notable change under [Unreleased], then re-run." >&2
    exit 1
fi

# ── GATE: the short project brochure builds inside its page + size limits ─────
# publish.sh rebuilds it at the new version; checked here so a failure can't leave a half-cut release.
if ! brochure_log="$(python3 src/generators/generate_brochure.py --edition proposal 2>&1)"; then
    echo "GATE FAILED — the short project brochure does not build:" >&2
    echo "$brochure_log" | tail -5 >&2
    exit 1
fi

echo "Changes queued for release $VERSION:"
echo "$unreleased" | sed 's/^/    /'
if [[ "${RELEASE_ASSUME_YES:-}" == 1 || ! -t 0 ]]; then
    echo "Non-interactive (or RELEASE_ASSUME_YES=1) — proceeding with release $VERSION."
else
    read -r -p "Promote, tag, and publish GitHub release $VERSION? [y/N] " ans
    [[ "$ans" == [yY] ]] || { echo "aborted."; exit 1; }
fi

DATE="$(date +%Y-%m-%d)"
# ── Promote [Unreleased] -> [VERSION] — DATE, leaving a fresh empty [Unreleased] ──
tmp="$(mktemp)"
awk -v ver="$VERSION" -v d="$DATE" '
    /^## \[Unreleased\]/ {
        print "## [Unreleased]"; print "";
        print "### Tidy-up"; print ""; print "_Nothing yet._"; print "";
        print "### Research"; print ""; print "_Nothing yet._"; print "";
        print "## [" ver "] — " d;
        next
    }
    { print }
' "$RL" > "$tmp" && mv "$tmp" "$RL"

# Regenerate every title-block diagram so its version stamp (left cell) == the just-promoted
# $VERSION — the stamp is read from RELEASE.md via tbs_version at generation time.
echo "Regenerating diagrams at v$VERSION ..."
bash "$SCRIPT_DIR/scripts/regenerate_diagrams.sh"

git add "$RL" docs/assets/*.png docs/assets/proposal/*.png
git commit -q -m "release $VERSION"

# Publish the new-version site + brochures (full, short and classroom). The version is DERIVED from the just-promoted
# RELEASE.md (single source, via tbs_version), so the site footer + PDF stamp pick up $VERSION
# automatically — nothing else to bump.
echo "Publishing site + brochures at $VERSION ..."
bash "$SCRIPT_DIR/scripts/publish.sh"

git tag -a "$VERSION" -m "Release $VERSION"
git push origin HEAD --follow-tags

# ── GitHub release; notes = the just-promoted version section ──────────────────
notes="$(awk -v ver="$VERSION" 'index($0,"## ["ver"]")==1{f=1;next} f&&/^## /{exit} f{print}' "$RL")"
gh release create "$VERSION" --title "$VERSION" --notes "$notes"
echo "✓ Released $VERSION — https://github.com/alvinr/tbs/releases/tag/$VERSION"
