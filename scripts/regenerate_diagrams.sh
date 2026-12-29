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
# The sheets cut from the part definitions need build123d (src/cad/requirements.txt), which the shared venv does not have.
CAD_PY="${TBS_CAD_PYTHON:-$PY}"
if "$CAD_PY" -c "import build123d" >/dev/null 2>&1; then
    for s in $(sed -n 's|.*script: src/cad/\([a-z]*\)_sheets\.py,.*|\1|p' "$GEN_DIR/dependencies.yml"); do
        if PYTHONDONTWRITEBYTECODE=1 "$CAD_PY" "$ROOT/src/cad/sheets.py" "$s" --out "$ROOT/docs/assets" --jobs 4 >/dev/null 2>&1; then
            echo "  ok   src/cad $s"
        else
            echo "  FAIL src/cad $s"; fail=1
        fi
    done
else
    echo "  FAIL src/cad sheets: set TBS_CAD_PYTHON to a Python that has build123d (docs/research.md, Run it)"; fail=1
fi
[ "$fail" -eq 0 ] && echo "✓ all title-block diagrams regenerated" || { echo "✗ some generators failed"; exit 1; }
