#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
#
# regenerate_diagrams.sh — re-run every diagram generator that draws a title block, so the version
# stamp (left cell, read from RELEASE.md via tbs_version) is current. Run after a RELEASE.md version
# bump (release.sh calls this) or after a title_block change. Uses the activated venv python3.
#
#   bash scripts/regenerate_diagrams.sh
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # repo root (this script lives in scripts/)
GEN_DIR="$ROOT/src/generators"
PY="${PY:-python3}"

fail=0
for f in "$GEN_DIR"/generate_*.py; do
    grep -q "title_block" "$f" || continue          # only title-block diagrams carry the version
    name="$(basename "$f")"
    grep -q "script: src/generators/$name," "$GEN_DIR/dependencies.yml" || continue   # its sheets now come from src/cad
    if "$PY" "$f" >/dev/null 2>&1; then
        echo "  ok   $name"
    else
        echo "  FAIL $name"; fail=1
    fi
done
# The sheets cut from the part definitions need build123d (src/cad/requirements.txt).
CAD_PY="${TBS_CAD_PYTHON:-$PY}"
if "$CAD_PY" -c "import build123d" >/dev/null 2>&1; then
    systems=$(sed -n 's|.*script: src/cad/\([a-z]*\)_sheets\.py,.*|\1|p' "$GEN_DIR/dependencies.yml")
    # every system in one queue, so none waits for another's slowest sheet
    if PYTHONDONTWRITEBYTECODE=1 "$CAD_PY" "$ROOT/src/cad/sheets.py" $systems --out "${TBS_DIAGRAMS_DIR:-$ROOT/docs/assets}" --jobs 0 2>&1; then
        echo "  ok   src/cad:" $systems
    else
        echo "  FAIL src/cad (the sheets are named above)"; fail=1
    fi
else
    echo "  FAIL src/cad sheets: build123d is missing: pip install -r requirements.txt with the .venv activated"; fail=1
fi
[ "$fail" -eq 0 ] && echo "✓ all title-block diagrams regenerated" || { echo "✗ some generators failed"; exit 1; }
