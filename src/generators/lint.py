# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""lint.py — TBS-001 commit-time drift linter (Phase 3 of drift-reduction-plan.md).

Two tiers so we can add rules safely (the labeling-rules pattern):
  GATES    — deterministic, zero-false-positive checks. Failure BLOCKS the commit.
  WARNINGS — heuristic checks that surface drift candidates. Printed, but do NOT block.
             A warning graduates to a GATE once it is proven clean + low-false-positive.

Exit 0 = no gate failed, 1 = a gate failed.  Pre-commit blocks on exit 1 (bypass: --no-verify).
Heuristic *advisory* scans that aren't drift-gates live in check_consistency.py (on-demand audit).

Run by hand any time:  python3 src/generators/lint.py
Ratchet baselines (ratchet_baselines.json): python3 src/generators/lint.py --ratchet-baseline  (lowers only;
`--admit <file>|purchased-part-gaps|fastener-no-spec ...` raises the named entries to today's count — say why in the commit).
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # not `git rev-parse --show-toplevel`: a hook run from a linked worktree gets GIT_DIR and it returns HERE


def _md_files() -> list[str]:
    return sorted(f for f in os.listdir(ROOT) if f.endswith(".md"))


# ── GATE: costing reconciliation ─────────────────────────────────────────────
def gate_costing() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "costing.py"), "--check"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: doc cost-tables match their costing.py generator (the block injector) ──
def gate_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "costing.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: filled fact placeholders match the registry (the fact injector) ──
def gate_fact_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "facts.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: parts doc-blocks match parts.py (the registry block injector) ──
def gate_parts_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "parts.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: costing's registry-backed section totals == parts.system_total (parts = source of record) ──
def gate_registry_reconcile() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "costing.py"), "--check-registry"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: report editorial gates — American spelling + every source citation hyperlinked ──
def gate_editorial() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "editorial_lint.py"), "--gates"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: subject-distance optics tables are generated from the constants (optics_tables.py) ──
def gate_optics_tables() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "optics_tables.py")],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: film-plane pose tables are generated from the constants (film_plane_poses.py) ──
def gate_film_poses() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "film_plane_poses.py")],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: Alternative Process procedure is generated from the Operating Manual + its change file ──
def gate_step_refs() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_step_refs.py")],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: energy doc-blocks match calculate_energy_budget.py (the block injector) ──
def gate_alt_procedure() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "alt_procedure.py")],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: energy doc-blocks match calculate_energy_budget.py (the block injector) ──
def gate_energy_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "calculate_energy_budget.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: weight doc-blocks match generate_weight_analysis.py (the block injector) ──
def gate_weight_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "generate_weight_analysis.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: walkway §9 load table matches walkway_load.py (the block injector) ──
def gate_walkway_load_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "walkway_load.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: hinged-panel §2.4 movable-weight table matches generate_movable_panel_weight.py ──
def gate_movable_weight_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "generate_movable_panel_weight.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── GATE: dependency-map §1 registry matches tbs_constants.py (the block injector) ──
def gate_depmap_blocks() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "inject_dependency_map.py"), "--check-blocks"],
                       capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


# ── WARNING: facts-registry agreement (facts.py vs every doc) ────────────────
def warn_facts() -> tuple[bool, list[str]]:
    sys.path.insert(0, HERE)
    import facts  # noqa: E402
    issues = []
    for fname in _md_files():
        text = open(os.path.join(ROOT, fname), encoding="utf-8").read()
        for key, fact in facts.FACTS.items():
            canon = float(fact["value"])
            for pat in fact["aliases"]:
                for m in re.finditer(pat, text):
                    try:
                        got = float(m.group(1).replace(",", ""))   # tolerate 2,362 / 1,600
                    except (ValueError, IndexError):
                        continue
                    if abs(got - canon) > 1e-6:
                        line = text.count("\n", 0, m.start()) + 1
                        issues.append(f"{fname}:{line}  {key}={got} (canonical {canon:g}) "
                                      f"-> '{m.group(0).strip()}'")
    return (not issues), (issues or ["all registered facts agree across docs"])


# ── WARNING: editorial-review list covers every published doc (the hand-kept list can silently miss
# one — that's how cost-analysis-report.md was reviewed-complete-but-unlisted). Flags only the
# 'published but unlisted' direction; editorial entries for unpublished docs (§E meta, superseded
# reports pending a retire decision) are intentional and not flagged. ──
def warn_editorial_list() -> tuple[bool, list[str]]:
    pub = open(os.path.join(ROOT, "scripts", "publish.sh"), encoding="utf-8").read()
    m = re.search(r"MD_FILES=\((.*?)\)", pub, re.DOTALL)
    published = {os.path.basename(f) for f in re.findall(r'"([^"]+\.md)"', m.group(1))} if m else set()
    published.add("project-summary.md")                         # the home page (synced separately)
    todo = open(os.path.join(ROOT, "docs", "editorial-review-todo.md"), encoding="utf-8").read()
    listed = {os.path.basename(f) for f in re.findall(r"^- \[[ x]\]\s+(\S+\.md)", todo, re.M)}
    missing = sorted(published - listed)
    issues = [f"{f} is published (publish.sh MD_FILES) but has no editorial-review-todo.md entry"
              for f in missing]
    return (not issues), (issues or ["every published doc has an editorial-review entry"])


# ── WARNING: all-diagrams.md gallery covers every generated diagram PNG. The gallery is a hand-kept
# index, so a NEW SHEET on an existing generator silently misses it (electrical-sheet4/5,
# hingepanel-sheet6 were added to existing generators and never reached the gallery). Flags only the
# 'generated but ungalleried' direction. ──
def warn_gallery_coverage() -> tuple[bool, list[str]]:
    # Generated PNGs now share docs/assets/ with the static logos, so list the AUTHORITATIVE
    # generated set from dependencies.yml (the script→output map) rather than the directory —
    # that excludes the static images for free and can't drift from what the generators write.
    deps = _deps()
    generated = {os.path.basename(o) for e in deps.ENTRIES.values()
                 for o in e["outputs"] if o.endswith(".png") and "/proposal/" not in o}   # the brochure's own copies
    gallery = open(os.path.join(ROOT, "docs", "all-diagrams.md"), encoding="utf-8").read()
    referenced = {os.path.basename(p) for p in re.findall(r"assets/([^)\s]+\.png)", gallery)}
    missing = sorted(generated - referenced)
    issues = [f"{f} is generated (docs/assets/) but not in all-diagrams.md" for f in missing]
    return (not issues), (issues or ["every generated diagram PNG is in the all-diagrams gallery"])


# ── WARNING: parts registry reconciles with costing (drift-reduction Phase 5). As systems are
# migrated into parts.py, each must sum to costing.EXPECTED[system]; advisory until Phase 3 flips the
# cost source, then it becomes the authority. ──
def warn_parts_reconcile() -> tuple[bool, list[str]]:
    try:
        import parts
    except Exception as e:                                       # parts.py not present yet
        return True, [f"parts registry not loaded ({e})"]
    errs = parts.self_check()
    n = len(parts.systems())
    return (not errs), (errs or [f"parts registry reconciles with costing ({n} system(s) migrated)"])


# McMaster SKU format, e.g. 6440K64 — digits, one uppercase letter, digits.
_MM_SKU = re.compile(r"^\d+[A-Z]\d+$")


def warn_parts_identity() -> tuple[bool, list[str]]:
    """Procurement-identity integrity: a part_no must belong to its named supplier, and any part
    carrying a SKU must carry an explicit URL (the worklist auto-guesses mcmaster.com/<sku>
    otherwise — which fabricates a wrong, often dead link on a non-McMaster row). Surfaced by
    build_parts_worklist.py; this keeps new violations from creeping in. Advisory while the
    worklist is being cleared."""
    try:
        import parts
    except Exception as e:
        return True, [f"parts registry not loaded ({e})"]
    mismatch, no_url = [], []
    for p in parts.PARTS:
        pn, url = (p.part_no or "").strip(), (p.url or "").strip()
        if pn and _MM_SKU.match(pn) and "McMaster" not in (p.supplier or "") and not url:
            # Only a risk when the URL is auto-guessed: the worklist would fabricate
            # mcmaster.com/<sku> for a non-McMaster row. An explicit URL disambiguates —
            # Grainger (e.g. 795M51) legitimately shares McMaster's alphanumeric SKU format.
            mismatch.append(f"{p.key}: McMaster-format SKU {pn}, non-McMaster supplier {p.supplier!r}, and no explicit URL")
        if pn and not url:
            no_url.append(f"{p.key}: has SKU {pn} but no url (auto-guessed, unverified)")
    msgs = mismatch + no_url
    if not msgs:
        return True, ["every SKU matches its supplier and carries an explicit URL"]
    return False, [f"{len(mismatch)} SKU↔supplier mismatch, {len(no_url)} SKU-without-URL "
                   f"(run build_parts_worklist.py → fill parts-worklist.csv → apply_parts_csv.py):",
                   *msgs]


# ── WARNING: markdown table arithmetic (every declared TOTAL = sum of its column) ──
# Cells may be a single value ($25, ~$25, **$25**) or a low–high range
# ($25–$45, $25 - $45, $25 to $45). Ranges are checked at BOTH bounds so a
# range-format total can't slip past the way a scalar total can't.
_MONEY = re.compile(r"^\*{0,2}~?\$?([\d,]+)\*{0,2}$")
_MONEY_RANGE = re.compile(
    r"^\*{0,2}~?\$?([\d,]+)\s*(?:–|—|-|to)\s*~?\$?([\d,]+)\*{0,2}$")


def _int(s: str):
    try:
        return int(s.replace(",", ""))
    except ValueError:
        return None


def _money(cell: str):
    """Parse a scalar money cell. Returns an int or None (kept for callers that
    only accept a single value)."""
    m = _MONEY.match(cell.strip())
    return _int(m.group(1)) if m else None


def _money_range(cell: str):
    """Parse a money cell that may be scalar or a low–high range.
    Returns (lo, hi) — a scalar yields (v, v) — or None if it isn't money."""
    s = cell.strip()
    m = _MONEY_RANGE.match(s)
    if m:
        lo, hi = _int(m.group(1)), _int(m.group(2))
        return None if lo is None or hi is None else (lo, hi)
    v = _money(s)
    return None if v is None else (v, v)


def _cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _check_table(fname, start, block, issues):
    rows = [_cells(r) for r in block]
    tot_idx = next((k for k, r in enumerate(rows)
                    if r and re.search(r"\btotal\b", r[0], re.I)), None)
    if tot_idx is None:
        return
    if re.search(r"\(.*\)", rows[tot_idx][0]):           # scenario/selection total ("... (mid-range)"), not a column sum
        return
    data = [r for k, r in enumerate(rows)
            if k != tot_idx and not all(set(c) <= set("-: ") for c in r)]
    if len(data) < 2:                                    # need a header + >=1 data row
        return
    for col in range(1, len(rows[tot_idx])):
        tot = _money_range(rows[tot_idx][col])
        if tot is None:
            continue
        pairs, ok = [], True
        for r in data[1:]:                               # data[0] is the header row
            v = _money_range(r[col]) if col < len(r) else None
            if v is None:                                # ambiguous cell -> skip column (no FP)
                ok = False
                break
            pairs.append(v)
        if not ok or not pairs:
            continue
        # A scalar column (total and every row single-valued) is reported once,
        # unlabeled, as before; a range column is checked low and high separately.
        is_range = tot[0] != tot[1] or any(p[0] != p[1] for p in pairs)
        bounds = ((0, " (low)"), (1, " (high)")) if is_range else ((0, ""),)
        for b, label in bounds:
            s = sum(p[b] for p in pairs)
            t = tot[b]
            if abs(s - t) > max(round(0.01 * t), 15):    # tolerance absorbs '~$' rounding
                issues.append(f"{fname}:{start + tot_idx + 1}  col{col}: TOTAL ${t:,}{label} "
                              f"!= sum ${s:,} (Δ${abs(s - t):,})")


def warn_arithmetic() -> tuple[bool, list[str]]:
    issues = []
    for fname in _md_files():
        lines = open(os.path.join(ROOT, fname), encoding="utf-8").read().splitlines()
        i = 0
        while i < len(lines):
            if not lines[i].lstrip().startswith("|"):
                i += 1
                continue
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            _check_table(fname, i, lines[i:j], issues)
            i = j
    return (not issues), (issues or ["all declared TOTAL rows reconcile with their columns"])


# ── dependencies.yml — the single script -> output-file graph (deps.py loads it) ──
# The 2D<->3D drift class: a tbs_constants value changes but the generators/models that read it
# aren't re-run, so the diagrams/.rb/.skp go stale. `dependencies.yml` (validated below, can't drift)
# maps each script to the files it WRITES — grep finds which scripts read a changed constant, then
# this map names the SPECIFIC outputs that must be regenerated + staged.
_CONST = os.path.join("src", "generators", "tbs_constants.py")


def _git(args: list[str]) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT).stdout


_IMPORT_RE = re.compile(r"^\s*(?:from\s+([A-Za-z_]\w*)\s+import|import\s+([A-Za-z_]\w*))", re.M)


def _src_py_files() -> list[str]:
    files = []
    for base in ("src/generators", "src/models", "src/cad"):
        d = os.path.join(ROOT, base)
        for fn in os.listdir(d) if os.path.isdir(d) else []:
            if fn.endswith(".py"):
                files.append(os.path.join(base, fn))
    return files


def _transitive_importers(seed: set[str]) -> set[str]:
    """Grow a consumer set by the module-import graph: any src/ script that imports a module already
    in the set is ALSO a consumer (it reuses that module's builders → inherits its constant deps).
    Fixes the transitive miss that let water.skp — which reads tray/drain constants only via
    `import generate_sketchup_model as ov` — fall out of the cascade."""
    files = _src_py_files()
    mod2path = {os.path.splitext(os.path.basename(f))[0]: f for f in files}
    imports = {}  # path -> set of in-tree module basenames it imports
    for f in files:
        try:
            txt = open(os.path.join(ROOT, f), encoding="utf-8").read()
        except OSError:
            continue
        imports[f] = {mod for m in _IMPORT_RE.finditer(txt)
                      for mod in (m.group(1), m.group(2)) if mod in mod2path}
    result = set(seed)
    changed = True
    while changed:
        changed = False
        for f, mods in imports.items():
            if f in result:
                continue
            if any(mod2path.get(mod) in result for mod in mods):
                result.add(f)
                changed = True
    return result


def _grep_consumers(name: str) -> list[str]:
    out = subprocess.run(["grep", "-rlw", name, "src"], capture_output=True, text=True, cwd=ROOT).stdout
    direct = {f for f in out.split()
              if f.endswith(".py") and "tbs_constants" not in f and "__pycache__" not in f}
    return sorted(f for f in _transitive_importers(direct)
                  if "tbs_constants" not in f and "__pycache__" not in f)


def _deps():
    sys.path.insert(0, HERE)
    import deps  # noqa: E402
    return deps


def _draw(scr: str, td: str) -> tuple[list[str], dict]:
    """→ (command, environment) that writes `scr`'s outputs into folder `td`. The sheets of src/cad need build123d:
    TBS_CAD_PYTHON can name another interpreter that has it. Without it the command fails, and the caller reports every
    sheet it could not compare."""
    env = {**os.environ, "TBS_DIAGRAMS_DIR": td, "PYTHONDONTWRITEBYTECODE": "1"}
    m = _CAD_SHEETS.fullmatch(scr)
    if not m:
        return [sys.executable, os.path.join(ROOT, scr)], env
    return [os.environ.get("TBS_CAD_PYTHON") or sys.executable, os.path.join(ROOT, "src", "cad", "sheets.py"), m[1], "--out", td, "--jobs", "2"], env


_CAD_SHEETS = re.compile(r"src/cad/([a-z]+)_sheets(?:_\w+)?\.py")


def _sheet_script(path: str) -> str:
    """The script that draws the sheet functions in `path`: a system's src/cad sheets are split over <system>_sheets_a.py, _b.py …"""
    return _CAD_SHEETS.sub(r"src/cad/\1_sheets.py", path)


def _named_pngs(txt: str) -> tuple[set[str], list[re.Pattern]]:
    """The PNG names written in a script, and a pattern for each one that an f-string completes."""
    names = set(re.findall(r'"([\w.{}-]+\.png)"', txt))
    return {n for n in names if "{" not in n}, [re.compile(re.sub(r"\\{.*?\\}", r"[\\w-]+", re.escape(n))) for n in names if "{" in n]


# ── WARNING: dependencies.yml validity (self-check so the single source can't drift) ──
def warn_deps_valid() -> tuple[bool, list[str]]:
    deps = _deps()
    issues = []
    for name, e in deps.ENTRIES.items():
        scr = os.path.join(ROOT, e["script"])
        if not os.path.exists(scr):
            issues.append(f"{name}: script {e['script']} does not exist")
            continue
        txt = open(scr, encoding="utf-8").read()
        cad = _CAD_SHEETS.fullmatch(e["script"])
        if cad:
            import glob
            txt = "\n".join(open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(ROOT, "src", "cad", cad[1] + "_sheets*.py"))))
        named, patterns = _named_pngs(txt) if cad else (set(), [])
        for out in e["outputs"]:
            # .rb outputs are generated build artifacts (gitignored; the source_hash below is their
            # stand-in) — don't assert they exist on disk. .skp/.png are tracked deliverables.
            if not out.endswith(".rb") and not os.path.exists(os.path.join(ROOT, out)):
                issues.append(f"{name}: declared output {out} is missing on disk")
            base = os.path.basename(out)
            # The script must reference each output's basename it writes (png stem / .rb). The .skp
            # is built in the SketchUp app, never named in the script — so don't require it there.
            if not base.endswith(".skp") and base not in txt and f'"{os.path.splitext(base)[0]}"' not in txt and not any(p.fullmatch(base) for p in patterns):
                issues.append(f"{name}: script does not write its declared output {base}")
        # Reverse direction — UNDECLARED outputs: a .png/.svg the generator writes but that isn't in
        # the YAML (the gap that hid electrical-sheet1.png + panel-layout-back.png). A line carrying
        # DIAGRAMS_DIR + a filename literal catches every savefig form — f-string, os.path.join, and
        # `out = …`/`savefig(out)`. (Models build one .skp in-app + one .rb already validated above.)
        if e["kind"] == "generator":
            declared = {os.path.basename(o) for o in e["outputs"]}
            written = set()
            for line in txt.splitlines():
                if "DIAGRAMS_DIR" in line:
                    written |= set(re.findall(r"([A-Za-z0-9_.\-]+\.(?:png|svg))", line))
            written |= named
            for w in sorted(written - declared):
                issues.append(f"{name}: writes {w} but it is NOT declared in dependencies.yml")
        # Models carry the Sketchfab identity + staleness manifest — structural check only (cheap; the
        # source_hash is RECOMPUTED by --verify-all, not here). uid = single home (generators read it).
        if e["kind"] == "model":
            if not re.fullmatch(r"[0-9a-f]{32}", (e.get("uid") or "")):
                issues.append(f"{name}: missing/invalid uid in dependencies.yml (expected 32 hex)")
            embeds = e.get("embed_files") or []
            if not embeds:
                issues.append(f"{name}: no embed_files declared in dependencies.yml")
            for ef in embeds:
                if not os.path.exists(os.path.join(ROOT, ef)):
                    issues.append(f"{name}: embed_file {ef} does not exist")
            sh = e.get("source_hash") or ""
            if not (sh.startswith("sha256:") and len(sh) > 20 and not sh.endswith("PENDING")):
                issues.append(f"{name}: source_hash missing/PENDING (run manifest.py --update)")
    return (not issues), (issues or ["dependencies.yml agrees with the filesystem + scripts"])


def warn_web_models() -> tuple[bool, list[str]]:
    """Each docs/models3d/<name>.bin was built from the src/cad definitions and the constants as they are now, and every page's
    viewer opens a model and a scene that exist."""
    import glob
    import gzip
    import hashlib
    import json
    import struct
    from urllib.parse import unquote
    issues, n, scenes = [], 0, {}
    for p in sorted(glob.glob(os.path.join(ROOT, "docs", "models3d", "*.bin"))):
        n += 1
        name = os.path.splitext(os.path.basename(p))[0]
        d = gzip.open(p).read()
        head = json.loads(d[4:4 + struct.unpack("<I", d[:4])[0]])
        scenes[name] = set(head["scenes"])
        now = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else None
        for f in [f for f, was in head.get("defs", {}).items() if now(os.path.join(ROOT, "src", f)) != was]:
            issues.append(f"docs/models3d/{name}.bin was built before src/{f} changed — rebuild: cad/viewer.py {name} --site (run commands in docs/research.md)")
    shown = set()
    for p in (os.path.join(ROOT, "docs", rel) for rel in _published_docs()):
        for m in re.finditer(r'<iframe[^>]*src="([^"]*)"', open(p, encoding="utf-8").read()):
            got, page = re.search(r"models3d/viewer\.html\?m=([\w-]+)(?:&amp;scene=([^&\"]+))?", m[1]), os.path.relpath(p, ROOT)
            if not got:
                issues.append(f"{page}: embeds {m[1][:60]}, not the project's own viewer")
            elif got[1] not in scenes:
                issues.append(f"{page}: its 3D model docs/models3d/{got[1]}.bin does not exist")
            elif got[2] and unquote(got[2]) not in scenes[got[1]]:
                issues.append(f"{page}: 3D model {got[1]} has no scene {unquote(got[2])!r}")
            else:
                shown.add(got[1])
    issues += [f"docs/models3d/{name}.bin is on no page" for name in sorted(set(scenes) - shown)]
    page = open(os.path.join(ROOT, "docs", "models3d", "viewer.html"), encoding="utf-8").read()
    menu = set(re.findall(r'<option value="([\w-]+)"', page.split('id="model"')[-1].split("</select>")[0]))
    issues += [f"docs/models3d/viewer.html: the model menu and the .bin files differ on {name}" for name in sorted(menu ^ set(scenes))]
    return (not issues), (issues or [f"{n} web model(s) match their definitions, each on a page"])


def _changed_constants(staged) -> set:
    """Constants whose VALUE changed (or were added) in the staged tbs_constants diff.
    Comment-only edits are ignored: a constant is 'changed' only if its value expression
    (the RHS with any trailing ` # comment` stripped) differs between the old and new sides,
    or it is newly added. (Strips on `\\s#` so a `#hex` colour value isn't truncated.)"""
    if _CONST not in staged:
        return set()
    diff = _git(["diff", "--cached", "-U0", "--", _CONST])
    old, new = {}, {}
    for ln in diff.splitlines():
        if ln[:3] in ("+++", "---") or ln[:1] not in "+-":
            continue
        m = re.match(r"[+-]\s*([A-Z_][A-Z0-9_]*)\s*(?::[^=]+)?=\s*(.+)", ln)
        if not m:
            continue
        val = re.split(r"\s#", m.group(2), maxsplit=1)[0].strip()   # value expr, inline comment dropped
        (old if ln[0] == "-" else new)[m.group(1)] = val
    return {name for name, v in new.items() if old.get(name) != v}


def warn_missing_cascade() -> tuple[bool, list[str]]:
    staged = set(_git(["diff", "--cached", "--name-only"]).split())
    if _CONST not in staged:
        return True, ["no tbs_constants change staged"]
    changed = _changed_constants(staged) - {"DIAGRAMS_DIR", "PROJECT_ROOT"}   # path constants don't change diagram CONTENT
    if not changed:
        return True, ["tbs_constants staged, but no content-affecting constant changed"]
    deps = _deps()
    # group each changed constant's consumer scripts → (its outputs, the constants that reach it),
    # keeping only scripts with at least one UNstaged output (the ones worth checking).
    scripts = {}
    for c in sorted(changed):
        for scr in _grep_consumers(c):
            e = deps.for_script(scr)
            if e and any(o not in staged for o in e["outputs"]):
                scripts.setdefault(scr, (e["outputs"], set()))[1].add(c)
    # Cost guard: byte-diff regenerates each script (~1–2s). For a wide change (many consumers,
    # e.g. a core geometry constant) skip the regen and fall back to the cheap "not staged" list —
    # the dev regenerates everything for a real geometry change anyway. Narrow refactors (the
    # value-identical case we want to silence) stay under the cap and get the precise byte-diff.
    byte_diff = len(scripts) <= 5
    issues = []
    for scr in sorted(scripts):
        outs, cs = scripts[scr]
        unstaged = [o for o in outs if o not in staged]
        clabel = ", ".join(sorted(cs))
        pngs = [o for o in unstaged if o.endswith((".png", ".svg"))]
        models = [o for o in unstaged if not o.endswith((".png", ".svg"))]
        stale = _regen_diff(scr, pngs) if byte_diff else pngs   # cheap fallback: flag all unstaged
        for o in stale:
            issues.append(f"{o} is stale — regenerate + stage [{clabel}]")
        for o in models:  # .skp built in-app, .rb: can't auto-verify here → advisory
            issues.append(f"{o}: re-save/re-send + stage if affected (model) [{clabel}]")
    return (not issues), (issues or ["every output of the changed constants is up to date or staged"])


def _regen_diff(scr: str, pngs: list[str]) -> list[str]:
    """Regenerate `scr` into a temp DIAGRAMS_DIR (via the TBS_DIAGRAMS_DIR env override) and
    byte-compare each png to the working tree. Returns only the outputs that genuinely differ —
    a value-identical regeneration is byte-for-byte equal and is suppressed. If regeneration
    fails, returns all `pngs` (can't verify → keep flagging)."""
    import tempfile, filecmp
    if not pngs:
        return []
    with tempfile.TemporaryDirectory() as td:
        cmd, env = _draw(scr, td)
        r = subprocess.run(cmd, capture_output=True, cwd=ROOT, env=env)
        if r.returncode != 0:
            return pngs
        stale = []
        for o in pngs:
            fresh, cur = os.path.join(td, os.path.relpath(o, "docs/assets")), os.path.join(ROOT, o)
            if not (os.path.exists(fresh) and os.path.exists(cur) and filecmp.cmp(fresh, cur, shallow=False)):
                stale.append(o)
    return stale


# ── GATE: a plumbing-routing change must ship a refreshed interference report ──
# check_interference.py detects pipe-vs-solid clashes AND pipe-on-pipe CROSSINGS, but it needs the
# LIVE SketchUp model, so it can't run in this dependency-free hook. Instead the gate enforces the
# ARTIFACT: whenever a 3D routing generator is staged, its audit output (interference-report.txt)
# must be refreshed against the live model and staged too — so a reroute can't land without the
# crossing/clash audit having been run and its result committed for review (the report has no
# timestamp, so its diff shows exactly which interferences a commit adds or resolves).
_ROUTING_MARKERS = ("ruby_pipe_run(", "ruby_flex_run(", "ribbon_run(", "spipe(")   # CALL syntax, not a mention
_INTERFERENCE_REPORT = "src/models/interference-report.txt"


def _index_text(path: str) -> str | None:
    """Content of `path` as it will be COMMITTED (the staged/index blob), or None if not tracked."""
    r = subprocess.run(["git", "show", f":{path}"], capture_output=True, text=True, cwd=ROOT)
    return r.stdout if r.returncode == 0 else None


def _routing_sources_sha_index() -> str:
    """Recompute check_interference.routing_sources_sha from the INDEX (what's being committed), so
    the gate compares the report against the exact routing sources the commit will contain."""
    import hashlib
    parts = []
    for p in sorted(_git(["ls-files", "src/models/*.py"]).split()):
        if os.path.basename(p) == "check_interference.py":
            continue                      # the audit tool defines the markers as literals — not a generator
        t = _index_text(p)
        if t and any(mk in t for mk in _ROUTING_MARKERS):
            parts.append(p + "\0" + t)
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:12]


def _is_routing_gen(f: str) -> bool:
    if not (f.startswith("src/models/") and f.endswith(".py")) or os.path.basename(f) == "check_interference.py":
        return False
    t = _index_text(f) or ""
    return any(mk in t for mk in _ROUTING_MARKERS)


# SketchUp is retired on `research`, so there the report may come from the generated .rb instead
# (`--offline construction --write`; its second line says so). Every other branch still needs the live model's report.
_OFFLINE_BRANCH = "research"               # keep in sync with check_interference.OFFLINE_BRANCH
_OFFLINE_COUNTS = ("interferences", "pipe-on-pipe crossings", "pipe butt corners (missing elbow)", "floor sub-plate penetrations",
                   "solids inside a plywood backing", "valve clashes (body, union nut, handle, closed-handle sweep)",
                   "pipes through an electrical part", "parts inside a walkway cantilever",
                   "film-plane parts in a walkway over the focus travel", "pipes or cables through another part", "parts through another part",
                   "unsupported spans (>500mm)", "parts inside a container top side rail")


def _is_offline_report(rep: str) -> bool:
    return any(ln.startswith("source: OFFLINE") for ln in rep.splitlines()[:3])


def _offline_report_findings(rep: str) -> list[str]:
    """Everything an offline report still has open: a non-zero count, a count line that is missing, an [OPEN] bolt flag.
    (Offline-only box overlaps are listed one by one in check_interference._OFFLINE_KNOWN and not counted there.)"""
    out = []
    for name in _OFFLINE_COUNTS:
        m = re.search(rf"(?:^|  ){re.escape(name)}(?:=|: )(\d+)", rep, re.M)
        if not m:
            out.append(f"no result for '{name}'")
        elif int(m.group(1)):
            out.append(f"{name}: {m.group(1)}")
    if "grip-bolt orientation/grip flags:" not in rep:
        out.append("no result for the grip-bolt audit")
    return out + [ln.strip() for ln in rep.splitlines() if "[OPEN]" in ln]


def gate_interference_report() -> tuple[bool, list[str]]:
    branch = _git(["branch", "--show-current"]).strip()
    committed = _index_text(_INTERFERENCE_REPORT)
    offline = committed is not None and _is_offline_report(committed)
    cmd = "check_interference.py --offline construction --write" if branch == _OFFLINE_BRANCH else "check_interference.py --write"
    if offline and branch == _OFFLINE_BRANCH and (found := _offline_report_findings(committed)):
        return False, [f"{_INTERFERENCE_REPORT} (offline) has open findings — fix the geometry and re-run {cmd}:"] + ["  " + f for f in found]
    staged = set(_git(["diff", "--cached", "--name-only"]).split())
    routed = [f for f in sorted(staged) if _is_routing_gen(f)]
    if not routed:
        return True, ["no plumbing-routing generator staged"]
    expected = _routing_sources_sha_index()
    rep = committed
    if rep is None:
        return False, [f"staged a routing change ({', '.join(routed)}) but {_INTERFERENCE_REPORT} is not committed.",
                       "Run the audit and stage the report:",
                       f"    python3 src/models/{cmd} && git add src/models/interference-report.txt"]
    if offline and branch != _OFFLINE_BRANCH:
        return False, [f"{_INTERFERENCE_REPORT} was made OFFLINE, which only `{_OFFLINE_BRANCH}` accepts; `{branch}` needs the LIVE model's:",
                       f"    python3 src/models/{cmd} && git add src/models/interference-report.txt"]
    m = re.search(r"routing-sources-sha:\s*([0-9a-f]+)", rep)
    have = m.group(1) if m else "(none)"
    if have != expected:
        return False, [
            f"{_INTERFERENCE_REPORT} is STALE — its routing-sources-sha {have} != {expected} (the routing "
            f"source changed since the last audit).  Staged routing change: {', '.join(routed)}.",
            "Re-run the pipe-clash/crossing audit and stage it:",
            f"    python3 src/models/{cmd} && git add src/models/interference-report.txt",
        ]
    return True, [f"{'offline ' if offline else ''}interference report current with routing sources (sha {expected})"]


# ── GATE: no NEW unsupported span ────────────────────────────────────────────
# check_interference.span_pass walks every straight pipe/cable leaf in the live model and reports any stretch
# > 500mm that touches no clip, trunk, wall or board (a run hanging in free air — invisible to the clash
# audit). The committed report must carry its result, and no span outside span_allowlist.txt.
def gate_unsupported_spans() -> tuple[bool, list[str]]:
    rep = _index_text(_INTERFERENCE_REPORT)
    if rep is None:
        return True, ["no interference report yet (the routing gate handles its presence)"]
    if "unsupported spans (" not in rep:
        return False, [f"{_INTERFERENCE_REPORT} has no unsupported-span result — re-run the audit and stage it:",
                       "    python3 src/models/check_interference.py --write && git add src/models/interference-report.txt"]
    new = [ln.strip() for ln in rep.splitlines() if "[SPAN-NEW]" in ln]
    if new:
        return False, ["pipe/cable run(s) hanging in free air (> 500mm with no clip, trunk, wall or board) — "
                       "route them along a surface or add supports, then re-run --write:"] + ["  " + n for n in new]
    return True, ["no new unsupported span"]


def gate_cables_through_parts() -> tuple[bool, list[str]]:
    rep = _index_text(_INTERFERENCE_REPORT)
    if rep is None:
        return True, ["no interference report yet (the routing gate handles its presence)"]
    m = re.search(r"pipes or cables through another part=(\d+)", rep)
    if not m:
        return False, [f"{_INTERFERENCE_REPORT} has no run-through-part result — re-run the audit and stage it:",
                       "    python3 src/models/check_interference.py --write && git add src/models/interference-report.txt"]
    if int(m.group(1)):
        lines = rep[m.start():].splitlines()[1:1 + 2 * int(m.group(1))]
        return False, ["pipe(s) or cable(s) driven through another part — re-route, or name the intended contact in check_interference._RUN_CONTACTS:"] + \
                      ["  " + ln.strip() for ln in lines]
    return True, ["no new pipe or cable through another part"]


def gate_parts_through_parts() -> tuple[bool, list[str]]:
    rep = _index_text(_INTERFERENCE_REPORT)
    if rep is None:
        return True, ["no interference report yet (the routing gate handles its presence)"]
    m = re.search(r"^parts through another part=(\d+)", rep, re.M)
    if not m:
        return False, [f"{_INTERFERENCE_REPORT} has no part-against-part result — re-run the audit and stage it:",
                       "    python3 src/models/check_interference.py --offline construction --write && git add src/models/interference-report.txt"]
    if int(m.group(1)):
        lines = rep[m.start():].splitlines()[1:1 + 2 * int(m.group(1))]
        return False, ["part(s) through another part — fix, or name the intended contact in check_interference._PART_CONTACTS:"] + \
                      ["  " + ln.strip() for ln in lines]
    return True, ["no new part through another part"]


# Real clashes found but not yet decided stay in check_interference._RUN_AWAITING / _PART_AWAITING: they don't block, so they are repeated here.
def warn_clashes_waiting() -> tuple[bool, list[str]]:
    rep = _index_text(_INTERFERENCE_REPORT) or ""
    lines, total = [], 0
    for m in re.finditer(r"clashes waiting for a decision=(\d+)", rep):
        total += int(m.group(1))
        lines += ["  " + ln.strip() for ln in rep[m.end():].splitlines()[1:1 + 2 * int(m.group(1))]]
    return not total, [f"{total} known clash(es) still in the model, waiting for a decision:"] + lines if total else []


# ── WARNING: un-sanctioned grip-bolt orientation/grip flags ──────────────────
# check_interference.py --bolts flags every structural through-bolt that is EDGE (< 1.5·D to a member
# edge — the BC-C/BC-W 3mm-edge class), FLOATING (pierces nothing), or PROJECT (shank runs past the grip).
# It needs the LIVE model, so (like the routing gate) it rides the committed interference report: its
# --bolts section tags each flag [OK <reason>] (triaged-benign, sanctioned in _SANCTIONED_BOLT) or
# [OPEN]. This advisory surfaces the [OPEN] ones — a new or regressed joint to fix or sanction. Refresh
# the report at pre-send: `python3 src/models/check_interference.py --write`.
def warn_open_bolt_flags() -> tuple[bool, list[str]]:
    path = os.path.join(ROOT, _INTERFERENCE_REPORT)
    if not os.path.exists(path):
        return True, ["no interference report yet (the routing gate handles its presence)"]
    opens = [ln.rstrip() for ln in open(path, encoding="utf-8").read().splitlines() if "[OPEN]" in ln]
    if opens:
        return False, ["un-sanctioned grip-bolt flag(s) — fix the joint, or sanction in "
                       "check_interference._SANCTIONED_BOLT with a reason:"] + ["  " + o.strip() for o in opens]
    return True, []


# ── WARNING: solids inside a plywood backing ─────────────────────────────────
# check_interference.ply_pass flags any solid sharing material with a ply board (a clip, bracket, filter or plate
# pushed into a backing — invisible to the pipe pass, which skips ply). Advisory while its first-run findings are
# triaged: it rides the committed interference report like the --bolts flags, and lists every hit there.
def warn_ply_intrusions() -> tuple[bool, list[str]]:
    path = os.path.join(ROOT, _INTERFERENCE_REPORT)
    if not os.path.exists(path):
        return True, ["no interference report yet (the routing gate handles its presence)"]
    rep = open(path, encoding="utf-8").read()
    m = re.search(r"solids inside a plywood backing: (\d+)", rep)
    if not m:
        return True, ["interference report predates the plywood pass (next --write adds it)"]
    if int(m.group(1)):
        lines = rep[m.end():].splitlines()[1:1 + 2 * int(m.group(1))]
        return False, ["solid(s) inside a plywood backing — move the part onto the face, or sanction it in "
                       "check_interference._PLY_SANCTIONED with a reason:"] + ["  " + ln.strip() for ln in lines]
    return True, []


# ── WARNING: hardwired literal that should be a tbs_constants reference ──────
# The "should have been a constant" drift class (Phase 4): a generator/model carries a numeric
# literal that equals a tbs_constants value instead of importing it — so when the constant changes,
# the literal silently goes stale (exactly the calculate_energy_budget BLUE_SUPPLY_L=1800 case).
# Two tiers:
#   HIGH  — a module assignment `NAME = <lit>` where NAME *is* a constant and the file doesn't import
#           it: a re-declaration that shadows/duplicates the source. Near-zero false positive.
#   MAYBE — a bare literal equal to a DISTINCTIVE constant value (uniquely-owned, |v|>=50, and NOT a
#           round multiple of 10) in a file that already works with tbs_constants. The round-number
#           filter is the key precision lever: coincidental matches cluster on round values (90, 400,
#           1000), while genuine "should-be-a-constant" dimensions are oddly specific (1016, 114, 2362).
_INFRA = {"tbs_constants.py", "lint.py", "facts.py", "costing.py", "check_consistency.py", "setup_docs.py"}


def _constants() -> tuple[dict, dict]:
    sys.path.insert(0, HERE)
    import tbs_constants as K  # noqa: E402
    by_name, by_val = {}, {}
    for n in dir(K):
        if n.startswith("_") or not n.isupper():
            continue
        v = getattr(K, n)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        by_name[n] = float(v)
        by_val.setdefault(round(float(v), 5), []).append(n)
    distinctive = {v: names[0] for v, names in by_val.items()
                   if len(names) == 1 and abs(v) >= 50 and v % 10 != 0}   # non-round → specific
    return by_name, distinctive


def _scan_files() -> list[str]:
    out = []
    for base in ("generators", "models"):
        d = os.path.join(ROOT, "src", base)
        if os.path.isdir(d):
            out += [os.path.join(d, f) for f in sorted(os.listdir(d))
                    if f.endswith(".py") and f not in _INFRA]
    return out


def _imported_from_constants(text: str) -> set[str]:
    names = set()
    for m in re.finditer(r"from\s+tbs_constants\s+import\s+([^\n#]+(?:\\\n[^\n#]+)*)", text):
        for part in m.group(1).replace("(", " ").replace(")", " ").replace("\\", " ").split(","):
            base = part.strip().split(" as ")[0].strip()
            if base:
                names.add(base)
    return names


def _num(tok_string: str):
    s = tok_string.replace("_", "")
    try:
        return float(int(s))
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return None


def _scan_hardwired(paths: list[str]) -> list[str]:
    import tokenize
    by_name, distinctive = _constants()
    issues = []
    for path in paths:
        rel = os.path.relpath(path, ROOT)
        text = open(path, encoding="utf-8").read()
        imported = _imported_from_constants(text)
        uses_module = bool(re.search(r"import\s+tbs_constants", text))
        # Tier HIGH — `NAME = <lit>` re-declaring a same-named constant the file doesn't import.
        for i, line in enumerate(text.splitlines(), 1):
            m = re.match(r"\s*([A-Z_][A-Z0-9_]*)\s*=\s*(-?\d+(?:\.\d+)?)\s*(?:#.*)?$", line)
            if m and m.group(1) in by_name and m.group(1) not in imported:
                if abs(_num(m.group(2)) - by_name[m.group(1)]) < 1e-6:
                    issues.append(f"{rel}:{i}  [HIGH] re-declares `{m.group(1)}` = {m.group(2)} "
                                  f"(== tbs_constants.{m.group(1)}) — import it, don't copy")
        # Tier MAYBE — bare literal == a distinctive constant value, in a constant-aware file.
        if not uses_module:
            continue
        try:
            with open(path, "rb") as fb:
                for tok in tokenize.tokenize(fb.readline):
                    if tok.type != tokenize.NUMBER:
                        continue
                    val = _num(tok.string)
                    if val is None:
                        continue
                    name = distinctive.get(round(val, 5))
                    if name and name not in tok.line:        # not already cross-referenced on the line
                        issues.append(f"{rel}:{tok.start[0]}  [maybe] literal {tok.string} == "
                                      f"tbs_constants.{name} — reference the constant?")
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
    return issues


def warn_hardwired_literals() -> tuple[bool, list[str]]:
    """Pre-commit warning — scoped to STAGED files so it flags hardwiring at the point you add it,
    not the whole pre-existing backlog on every commit. Use `lint.py --literals` for a full scan."""
    staged = set(_git(["diff", "--cached", "--name-only"]).split())
    paths = [p for p in _scan_files() if os.path.relpath(p, ROOT) in staged]
    if not paths:
        return True, ["no generator/model files staged"]
    issues = _scan_hardwired(paths)
    return (not issues), (issues or ["no hardwired literals in the staged files"])


# ── DUPLICATION-EQUALITY: two functions that build the SAME part must emit the same geometry ──
# The "NB: keep in sync" drift class (Phase 4): a part is built by two duplicated emitters (the
# overview re-implements the specialised model's geometry inline). Rather than trust a comment, we
# CALL both emitters, record the geometry their helpers emit (monkeypatch ruby_box/cylinder/pipe to
# capture args instead of Ruby text), and compare. Two pairs, two comparison modes:
#   electrical EP core — power_core() vs electrical(): SAME world frame (both use EP_X/constants),
#       so compare ABSOLUTE geometry per canonical part-key (catches dimension/offset/PV-path drift).
#   walkway bracket    — _cantilever_parts(std/wide) vs walkway_brackets(): different frames +
#       a parameterised loop, so compare the position-invariant SET of part SIZE-signatures.
_MODELS = os.path.join(ROOT, "src", "models")
_HELPERS = ("ruby_box", "ruby_cylinder", "ruby_pipe_run", "ruby_flex_run",
            "ruby_flex_duct", "ruby_coil_cord")


def _models_on_path():
    for p in (_MODELS, HERE):
        if p not in sys.path:
            sys.path.insert(0, p)


def _record(run) -> list:
    """Run `run()` with the ov geometry helpers monkeypatched to record (kind, name, nums)."""
    _models_on_path()
    import generate_sketchup_model as ov  # noqa: E402
    rec = []

    def box(name, x, y, z, w, d, h, color=None, alpha=None, both_sides=False, **k):
        rec.append(("box", name, (x, y, z, w, d, h))); return ""

    def cyl(name, cx, cy, cz, radius, height, color=None, alpha=None, **k):
        rec.append(("cyl", name, (cx, cy, cz, radius, height))); return ""

    def pipe(name, waypoints, r, color=None, alpha=None, **k):
        rec.append(("pipe", name, (tuple(tuple(p) for p in waypoints), r))); return ""

    def duct(name, p1, p2, r, color=None, alpha=None, **k):
        rec.append(("pipe", name, ((tuple(p1), tuple(p2)), r))); return ""

    def coil(name, waypoints, r=5.0, color=None, alpha=None, **k):
        rec.append(("pipe", name, (tuple(tuple(p) for p in waypoints), r))); return ""

    stub = {"ruby_box": box, "ruby_cylinder": cyl, "ruby_pipe_run": pipe,
            "ruby_flex_run": pipe, "ruby_flex_duct": duct, "ruby_coil_cord": coil}
    orig = {nm: getattr(ov, nm) for nm in _HELPERS}
    patched = []  # (module, name, original) — helpers are imported by-name into several modules
    for mod in list(sys.modules.values()):
        if not mod:
            continue
        for nm in _HELPERS:
            if getattr(mod, nm, None) is orig[nm]:
                patched.append((mod, nm, orig[nm])); setattr(mod, nm, stub[nm])
    try:
        run()
    finally:
        for mod, nm, o in patched:
            setattr(mod, nm, o)
    return rec


def _geom(kind, nums):
    """Normalise a recorded primitive to a comparable tuple (rounded; color/name dropped)."""
    if kind == "box":
        return ("box",) + tuple(round(v, 1) for v in nums)
    if kind == "cyl":
        return ("cyl",) + tuple(round(v, 1) for v in nums)
    pts, r = nums
    return ("pipe", tuple(tuple(round(c, 1) for c in p) for p in pts), round(r, 1))


def _ep_key(name: str):
    """Canonical key for an EP-core part shared by power_core() and electrical(). Battery-side parts
    (cables, MRBF) are NOT shared — exclude them. Feeds are matched before their endpoint words
    (a 'PV feed -> MPPT' / 'main feed -> disconnect' name mentions the endpoint but isn't it)."""
    n = name.lower().strip()
    if any(x in n for x in ("battery", "cable", "mrbf", "cct e feed")):   # the Cct-E feed names its fuse but isn't it
        return None
    if "pv feed" in n:
        return "pv-feed"
    if "main feed" in n:
        return "main-feed"
    if n.startswith("enclosure") or "ep enclosure" in n:
        return "enclosure"
    if n.startswith("mppt controller"):
        return "mppt"
    if n.startswith("fuse block base"):
        return "fuseblock"
    m = re.search(r"\bfuse ([a-g])\b", n)
    if m:
        return "fuse-" + m.group(1)
    if n.startswith("solar busbar"):
        return None
    if "busbar (+)" in n:
        return "busbar+"
    if "busbar (-)" in n:
        return "busbar-"
    if "main disconnect" in n:
        return "disconnect"
    return None


def _check_electrical() -> list[str]:
    _models_on_path()
    import generate_sketchup_model as ov
    import generate_electrical_model as em
    P = {_ep_key(n): _geom(k, g) for k, n, g in _record(em.power_core) if _ep_key(n)}
    E = {_ep_key(n): _geom(k, g) for k, n, g in _record(ov.electrical) if _ep_key(n)}
    issues = []
    for key in sorted(P):
        if key not in E:
            issues.append(f"electrical EP core: power_core emits '{key}' but electrical() does not")
        elif P[key] != E[key]:
            issues.append(f"electrical EP core: '{key}' geometry differs — "
                          f"power_core {P[key]} vs electrical() {E[key]}")
    return issues


# Each pair: (label, check-fn, trigger-files, staged_warn, accepted). `staged_warn` gates the
# pre-commit warning (True only for a PRECISE same-frame equality with no false positives).
# `accepted` documents an EXPECTED, signed-off difference, reported as expected (not drift).
# (The walkway-bracket pair was RETIRED 2026-10-22: the aggregation refactor made walkway_brackets()
#  a single shared builder in the walkway model that overview/construction CALL — no re-implementation
#  to compare, so the cross-file duplication it guarded no longer exists. See CHECK G's alias layer.)
_DUP_PAIRS = [
    ("electrical EP core (power_core ↔ electrical)", _check_electrical,
     ["src/models/generate_electrical_model.py", "src/models/generate_sketchup_model.py"], True, None),
]


def _duplication_findings(pairs) -> list[str]:
    out = []
    for label, fn, *_ in pairs:
        try:
            found = fn()
        except Exception as e:  # a model refactor broke the harness — surface it, don't crash the hook
            out.append(f"{label}: check could not run ({type(e).__name__}: {e})")
            continue
        out += [f"{label}: {m.split(': ', 1)[1]}" if ': ' in m else f"{label}: {m}" for m in found]
    return out


def warn_duplication() -> tuple[bool, list[str]]:
    """Pre-commit warning — only the PRECISE pairs (staged_warn=True), and only when one of their
    files is staged. The LOD-ambiguous walkway pair is `lint.py --duplication` (on-demand) only."""
    staged = set(_git(["diff", "--cached", "--name-only"]).split())
    pairs = [p for p in _DUP_PAIRS if p[3] and staged.intersection(p[2])]
    if not pairs:
        return True, ["no precise duplicated-geometry source files staged"]
    issues = _duplication_findings(pairs)
    return (not issues), (issues or ["staged duplicated emitters agree"])


# ── Cross-file emitter RATCHET ───────────────────────────────────────────────
# A component's geometry must have ONE owning builder that every model calls — never a divergent copy.
# This detects the copies STATICALLY: any component NAME emitted as a `ruby_*` literal first-arg in more
# than one model generator. The allowlist is the CURRENTLY-permitted set; the gate fails on any NEW
# duplicate AND on any STALE entry (a name no longer duplicated must be removed here in the SAME commit)
# — a one-way ratchet driving the count to zero as the 3D-dedup pass consolidates each cluster.
_EMIT_HELPERS = ("ruby_box", "ruby_cylinder", "ruby_bolt", "ruby_tri", "ruby_arc_wall",
                 "ruby_cone", "ruby_prism")
_EMITTER_DUP_ALLOW = {
    # PERMANENT — featureless per-model CONTEXT ghost (a plain floor slab; no details to drift):
    "Floor": "context ghost — featureless per-model floor slab, no drift risk",
    "Floor (context)": "context ghost — featureless per-model floor slab, no drift risk",
    # (Fan B mount band + Tray sump strainer foot CONSOLIDATED 2026-10-01 → single shared builders
    #  lt.fan_b_mount_panel / cp.sump_foot_valve; both removed from the allowlist.)
    "Pinhole wall": "ACCEPTED — pw draws a standalone-panel wall SECTION, mini_tbs a SCALE-TOY miniature "
        "(BOX_W×BOX_H); different representations for different focused models, not a shared component "
        "(same class as the context floors).",
}


def _cross_file_emitter_dups(min_models: int = 2) -> dict:
    """{name: [model files]} for every ruby_* literal component name emitted in `min_models`+ model
    generators (default 2 = the duplicate set). Pass min_models=1 for the full name→models map
    (check_consistency's CHECK G alias layer normalizes that so a relabeled copy can't slip past)."""
    import ast, glob
    nf: dict = {}
    for path in sorted(glob.glob(os.path.join(_MODELS, "generate_*.py"))):
        mod = os.path.basename(path)
        try:
            tree = ast.parse(open(path, encoding="utf-8").read())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.args:
                f = node.func
                nm = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
                a0 = node.args[0]
                if nm in _EMIT_HELPERS and isinstance(a0, ast.Constant) and isinstance(a0.value, str):
                    nf.setdefault(a0.value, set()).add(mod)
    return {k: sorted(v) for k, v in nf.items() if len(v) >= min_models}


def gate_emitter_dups() -> tuple[bool, list[str]]:
    detected = _cross_file_emitter_dups()
    allow = set(_EMITTER_DUP_ALLOW)
    issues = []
    for name, mods in sorted(detected.items()):
        if name not in allow:
            short = [m.replace("generate_", "").replace("_model.py", "").replace(".py", "") for m in mods]
            issues.append(f"NEW cross-file duplicate emitter {name!r} in {short} — "
                          f"give it ONE owning builder the other model calls")
    for name in sorted(allow - set(detected)):
        issues.append(f"stale allowlist entry {name!r} — no longer duplicated; "
                      f"remove it from _EMITTER_DUP_ALLOW (ratchet to zero)")
    return (not issues), (issues or [f"no un-allowlisted cross-file duplicate emitters "
                                     f"({len(detected)} allowlisted: {len(allow) - 2} pending, 2 context)"])


# ── Overview aggregation RATCHET (model-aggregation-plan.md Phase 3) ──────────
# `generate_sketchup_model.py` (overview) is a thin AGGREGATOR: it composes each subsystem's builder
# from that subsystem's own model. The allowlist below is the sanctioned set of functions overview may
# define — the aggregator itself, the container/camera-level geometry no sub-model owns, and the
# electrical COMPOSITION wrappers (which compose `em.*`, the target pattern). A NEW top-level def is a
# re-grown OWNED builder that belongs in its sub-model — so it can't silently drift from the sub-model
# the way the Cct-E/Cct-C wiring did. To add one, move it to a sub-model, or (if genuinely
# overview-level) allowlist it here with a reason. Bidirectional ratchet: a removed def must also be
# dropped from the allowlist in the same commit (overview shrinking toward pure aggregation is the goal).
_OVERVIEW_BUILDER_ALLOW = {
    "generate_ruby":      "the AGGREGATOR — overview's one job (composes every sub-model builder)",
    "overview_labels":    "the overview-scene label set",
    "scene_labels":       "the overview's per-scene label sets (composes each sub-model's own callouts per scene)",
    "scene_label_tag":    "names the overview's per-scene label tags",
    "container_shell":    "container-level geometry — the camera's own shell; no sub-model owns it",
    "far_wall":           "container-level geometry (sealed end wall); overview-level",
    "pinhole_assembly":   "the camera's pinhole — no dedicated sub-model; overview-level",
    "optical_cone":       "the camera's optical cone — overview-level",
    "image_cone":         "the image-circle cone guide (Film Plane scene) — overview-level, like optical_cone",
    "image_cone_geom":    "the image cone's apex / circle — feeds image_cone + its scene label",
    "electrical":         "COMPOSITION wrapper over em.* (target pattern — composes, not duplicates)",
    "ep_external_wiring": "COMPOSITION wrapper over em.*",
    "lighting_wiring":    "COMPOSITION wrapper over em.*",
    "fan_wiring":         "COMPOSITION wrapper over em.*",
    "evap_cooler":        "COMPOSITION wrapper over em.*",
    "shelf":              "accepted orphan — reverse context-ghost edge from electrical; no sub-model home yet",
}


def gate_aggregate_parts() -> tuple[bool, list[str]]:
    """Every part a subsystem model draws is in overview AND construction — a new builder goes into both by default
    (owner rule 2026-12-23); an omission is a listed exclusion in check_aggregates.py."""
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_aggregates.py")], capture_output=True, text=True)
    return r.returncode == 0, [(r.stdout + r.stderr).strip()]


def gate_solid_clash() -> tuple[bool, list[str]]:
    """No part runs through another, whatever the materials (true shapes). Reads the .rb files gate_aggregate_parts has just
    regenerated, so it stays after it in GATES. Accept a pair in src/models/solid_clash_allowlist.txt, with its reason."""
    from check_aggregates import AGGREGATES, SUBSYSTEMS
    r = subprocess.run([sys.executable, os.path.join(_MODELS, "check_solid_clash.py"), *AGGREGATES, *SUBSYSTEMS, "--no-regen"],
                       capture_output=True, text=True)
    return r.returncode == 0, [ln for ln in (r.stdout + r.stderr).splitlines() if "NEW " in ln or "Error" in ln]


def gate_overview_aggregation() -> tuple[bool, list[str]]:
    """Phase-3 ratchet: overview may define ONLY the sanctioned aggregator/container/composition
    functions. A new def is a re-grown owned builder (move it to its sub-model); a removed one is a
    stale allowlist entry (drop it here) — so overview can never silently re-grow owned geometry."""
    import ast
    path = os.path.join(_MODELS, "generate_sketchup_model.py")
    try:
        defs = [n.name for n in ast.parse(open(path, encoding="utf-8").read()).body
                if isinstance(n, ast.FunctionDef)]
    except (OSError, SyntaxError) as e:
        return False, [f"could not parse overview: {e}"]
    allow = set(_OVERVIEW_BUILDER_ALLOW)
    issues = [f"overview defines {n!r} — move it to its subsystem model, or if it is genuinely "
              f"overview-level add it to _OVERVIEW_BUILDER_ALLOW with a reason"
              for n in defs if n not in allow]
    issues += [f"stale allowlist entry {n!r} — overview no longer defines it; drop it from "
               f"_OVERVIEW_BUILDER_ALLOW" for n in sorted(allow - set(defs))]
    return (not issues), (issues or [f"overview is a pure aggregator ({len(defs)} sanctioned functions)"])


def warn_unused_imports() -> tuple[bool, list[str]]:
    """A generator/model that imports a name it no longer uses — code cruft that
    check_unused_imports.py (a release gate) strips with --fix. Surfaced here as a per-commit
    advisory so it's caught at commit time, not only at release (the EP re-lay orphaned 14 that
    slipped through). Re-export-aware: a name reached via `ov.NAME` counts as used, so hub
    re-exports aren't false-flagged."""
    sys.path.insert(0, HERE)
    import check_unused_imports as cui  # noqa: E402
    cwd = os.getcwd()
    os.chdir(ROOT)
    try:
        files = cui._files()
        reexports = cui.scan_reexports(files)
        issues = []
        for path in files:
            modname = os.path.basename(path)[:-3]
            _src, unused, err = cui.analyze(path, reexports.get(modname, set()))
            if err:
                issues.append(f"{path}: {err}")
                continue
            for node, dead in unused:
                for a in dead:
                    issues.append(f"{path}:{node.lineno} '{a.asname or a.name}' imported but unused "
                                  f"— run: python3 src/generators/check_unused_imports.py --fix")
    finally:
        os.chdir(cwd)
    return (not issues), (issues or ["no unused imports in generators/models"])


def warn_narrow_dep_guard() -> tuple[bool, list[str]]:
    """Optional numpy/matplotlib imports must be guarded with `except ImportError`, NOT
    `except ModuleNotFoundError`. A heavy dep installed for the WRONG arch/ABI (e.g. an arm64
    numpy .so loaded by an x86_64 python) fails `dlopen` with a *bare* ImportError — which
    ModuleNotFoundError does NOT catch — so the "runs dependency-free" fallback crashes instead of
    degrading. The value gates (weight/energy) must fall back to math, not crash, on a broken dep.
    (Broke a commit 2026-07-08: arm64 numpy under an x86_64 .venv python.)"""
    import re
    pat = re.compile(r"try:\s*\n(.*?)\n[ \t]*except\s+ModuleNotFoundError\b", re.DOTALL)
    issues = []
    for path in _scan_files():
        try:
            src = open(path, encoding="utf-8").read()
        except OSError:
            continue
        for m in pat.finditer(src):
            if re.search(r"(?m)^\s*(import|from)\s+(numpy|matplotlib)\b", m.group(1)):
                ln = src.count("\n", 0, m.start()) + 1
                issues.append(f"{os.path.relpath(path, ROOT)}:{ln} numpy/matplotlib guarded with "
                              f"`except ModuleNotFoundError` — use `except ImportError` "
                              f"(also catches a wrong-arch/ABI dlopen failure)")
    return (not issues), (issues or ["optional numpy/matplotlib guards use except ImportError"])


def warn_local_palette_redef() -> tuple[bool, list[str]]:
    """Advisory: a generator that redefines a tbs_constants palette/style name locally
    (FONT, BG, or a C_* color) is a single-source violation waiting to drift — the reader sees
    a shared palette name but the value is a private copy. An *exact* copy silently falls out of
    step the next time the canonical value changes; a *drifted* copy already disagrees (that is
    how five diagrams ended up drawing the wall a different gray). Either reference the constant,
    or give the local a genuinely distinct name. (The palette was hoisted into tbs_constants in
    2026-10; the remaining hits are the known drifted shades + electrical's tangled in-function
    blocks, being resolved per-case.)"""
    import re
    const_path = os.path.join(ROOT, "src", "generators", "tbs_constants.py")
    canon = {}
    for line in open(const_path, encoding="utf-8"):
        m = re.match(r'^(C_[A-Z0-9_]+|FONT|BG)\s*=\s*("(?:#[0-9A-Fa-f]{3,8}|[a-z]+)"|\{[^}]*\})', line)
        if m:
            canon[m.group(1)] = m.group(2).strip().lower()
    pat = re.compile(
        r'(?:^|;)\s*(C_[A-Z0-9_]+|FONT|BG)\s*=\s*'
        r'("(?:#[0-9A-Fa-f]{3,8}|[a-z]+)"|\{[^}]*\}|dict\([^)]*\))', re.MULTILINE)
    issues = []
    for path in _scan_files():
        if os.path.basename(path) == "tbs_constants.py":
            continue
        try:
            src = open(path, encoding="utf-8").read()
        except OSError:
            continue
        for m in pat.finditer(src):
            name = m.group(1)
            if name not in canon:
                continue
            ln = src.count("\n", 0, m.start()) + 1
            local = m.group(2).strip().lower()
            how = "exact copy" if local == canon[name] else f"DRIFTED: local {m.group(2).strip()} vs canonical {canon[name]}"
            issues.append(f"{os.path.relpath(path, ROOT)}:{ln} redefines palette name {name} ({how})")
    return (not issues), (issues or ["no generator redefines a tbs_constants palette/style name locally"])


def gate_license_headers() -> tuple[bool, list[str]]:
    """Every tracked .py / .rb / .md must carry the SPDX license header (AGPL-3.0-only + ©).
    Protects each source file at the source, independent of the rendered footer. Deterministic —
    a file either contains the SPDX marker or it does not (zero false positives)."""
    import subprocess
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        files = subprocess.check_output(
            ["git", "ls-files", "*.py", "*.rb", "*.md"]).decode().split()
        missing = []
        for f in files:
            try:
                if "SPDX-License-Identifier" not in open(f, encoding="utf-8").read():
                    missing.append(f)
            except OSError:
                pass
    finally:
        os.chdir(cwd)
    if missing:
        msgs = []
        for f in missing:
            if f.endswith(".rb"):
                msgs.append(f"{f} — generated .rb: add the header to its generator's Ruby preamble, then regenerate")
            elif f.endswith(".md"):
                msgs.append(f"{f} — add at top: <!-- SPDX-License-Identifier: AGPL-3.0-only --> / <!-- © 2026 Alvin Richards -->")
            else:
                msgs.append(f"{f} — add after the shebang: # SPDX-License-Identifier: AGPL-3.0-only / # © 2026 Alvin Richards")
        msgs.append("Rule: every .py/.rb/.md carries the license header (CLAUDE.md § License Headers).")
        return False, msgs
    return True, [f"all {len(files)} tracked .py/.rb/.md carry the license header"]


def gate_diagram_mm_native() -> tuple[bool, list[str]]:
    """Diagrams are authored in MILLIMETRES (CLAUDE.md → Drawing Style Conventions): geometry +
    plot coordinates are mm, aspect-equal, with mm view limits. A coordinate helper that SHRINKS mm
    into a small plot canvas via a sub-0.2 scale factor is the 'crammed-canvas' anti-pattern — draw in
    mm and, for a thin feature, exaggerate ONE axis with a NAMED factor (>1) instead. Exaggeration
    (mm*3) and mild compression (mm/1.35) are fine; only a >5× shrink of mm trips this.
    (Caught a ventilation blueprint drawn with sc=0.019 in a 24-unit canvas, 2026-11-18.) Also flags a
    ratio-form "mm → drawing unit" constant (SX = 12.0 / 5893.0) and an axes whose limits equal the figure
    size in inches (a schematic drawn in figure inches belongs in sheet mm). (Water System Sheets 1–2, 2026-11-19.)"""
    import re
    issues = []
    for path in _scan_files():
        if not os.path.basename(path).startswith("generate_"):
            continue
        try:
            src = open(path, encoding="utf-8").read()
        except OSError:
            continue
        small = {m.group(1): float(m.group(2))
                 for m in re.finditer(r"(?m)^\s*(\w+)\s*=\s*(0\.\d+)\b", src) if float(m.group(2)) < 0.2}
        for m in re.finditer(r"def\s+\w+\(\s*mm\s*\)\s*:([^\n]*)", src):
            body, ln = m.group(1), src.count("\n", 0, m.start()) + 1
            for lit in re.finditer(r"mm\s*\*\s*([0-9]*\.?[0-9]+)", body):
                if float(lit.group(1)) < 0.2:
                    issues.append(f"{os.path.relpath(path, ROOT)}:{ln} diagram not mm-native — `mm * {lit.group(1)}` shrinks mm into canvas units; author in mm")
            for lit in re.finditer(r"mm\s*/\s*([0-9]*\.?[0-9]+)", body):
                if float(lit.group(1)) > 5:
                    issues.append(f"{os.path.relpath(path, ROOT)}:{ln} diagram not mm-native — `mm / {lit.group(1)}` shrinks mm; author in mm")
            for var in re.finditer(r"mm\s*\*\s*([A-Za-z_]\w*)", body):
                if var.group(1) in small:
                    issues.append(f"{os.path.relpath(path, ROOT)}:{ln} diagram not mm-native — `mm * {var.group(1)}` ({var.group(1)}={small[var.group(1)]}) shrinks mm into canvas units; author in mm")
        rel = os.path.relpath(path, ROOT)
        # a "mm → drawing unit" constant written as a ratio (SX = 12.0 / 5893.0) and then multiplied in
        for m in re.finditer(r"(?m)^\s*([A-Za-z_]\w*)\s*=\s*([0-9]*\.?[0-9]+)\s*/\s*([0-9]*\.?[0-9]+)\s*(?:#.*)?$", src):
            nm, a, b = m.group(1), float(m.group(2)), float(m.group(3))
            if b >= 100 and a / b < 0.2 and re.search(rf"\*\s*{nm}\b|\b{nm}\s*\*", src):
                ln = src.count("\n", 0, m.start()) + 1
                issues.append(f"{rel}:{ln} diagram not mm-native — `{nm} = {m.group(2)} / {m.group(3)}` shrinks mm into canvas units; author in mm")
        # an axes whose data limits ARE the figure size in inches (figsize=(18, 12) + set_xlim(0, 18))
        fdefs = [(m.start(), m.group(1), m.group(2), m.group(3), m.group(4)) for m in
                 re.finditer(r"(?m)^\s*(\w+)\s*,\s*(\w+)\s*=\s*([0-9.]+)\s*,\s*([0-9.]+)\s*$", src)]
        for m in re.finditer(r"figsize\s*=\s*\(\s*([\w.]+)\s*,\s*([\w.]+)\s*\)", src):
            w, h = m.group(1), m.group(2)
            nxt = src[m.end():m.end() + 1500]
            fvars = {}
            for pos, a, b, va, vb in fdefs:          # the nearest preceding `FW, FH = 22.0, 15.0` wins
                if pos < m.start():
                    fvars[a], fvars[b] = va, vb
            for k, v in list(fvars.items()):
                nxt = re.sub(rf"\b{k}\b", v, nxt)
            w, h = fvars.get(w, w), fvars.get(h, h)
            if re.search(rf"set_xlim\(\s*0\s*,\s*{re.escape(w)}\s*\)", nxt) and re.search(rf"set_ylim\(\s*0\s*,\s*{re.escape(h)}\s*\)", nxt):
                ln = src.count("\n", 0, m.start()) + 1
                issues.append(f"{rel}:{ln} diagram not mm-native — axes limits are the figure size in inches ({w}×{h}); author in sheet mm")
    return (not issues), (issues or ["diagrams authored mm-native (no canvas scale factor)"])


def gate_pipe_fluid_colors() -> tuple[bool, list[str]]:
    """Water pipes are colored by what they carry (tbs_constants fluid palette): Blue = fresh,
    Brown = used/recycled, near-black = waste; a Blue-or-Brown line uses the mixed stripe helper.
    Fittings, port stubs and flex jumpers take the neutral fitting grey / C_FLEX, so black reads as
    waste only. Every pipe-drawing call in the water panel generators must name one of those colors
    (caught: filtered line in the filter-housing blue, waste in mid-grey, X3/X4 in check-valve
    purple, 2026-11-18). Dynamic color variables are not resolved."""
    import ast
    calls = {"ruby_pipe_run", "ruby_pipe", "pipe",
             "ruby_mixed_pipe_run", "ruby_coil_cord", "ruby_flex_run"}
    ok = {"C_BLUE", "C_PIPE_FRESH", "C_IBC_BROWN", "C_PIPE_RECYCLE", "C_PIPE_WASTE",
          "C_PIPE_FITTING", "C_FLEX", "C_VALVE"}
    msgs = []
    for rel in ("src/models/generate_corridor_water_panel.py", "src/models/generate_pinhole_water_panel.py"):
        tree = ast.parse(open(os.path.join(ROOT, rel)).read())
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            fn = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
            if fn not in calls:
                continue
            for a in list(n.args[1:]) + [k.value for k in n.keywords if k.arg in ("color", "color2")]:
                c = (a.attr if isinstance(a, ast.Attribute) and a.attr.startswith("C_") else
                     a.id if isinstance(a, ast.Name) and a.id.startswith("C_") else
                     a.value if isinstance(a, ast.Constant) and isinstance(a.value, str)
                     and re.fullmatch(r"#[0-9A-Fa-f]{6}", a.value) else None)
                if c and c not in ok:
                    msgs.append(f"{rel}:{n.lineno}  {fn}(…) color={c} — not a fluid/fitting color")
    for rel in ("src/models/generate_corridor_water_panel.py", "src/models/generate_pinhole_water_panel.py"):
        for i, line in enumerate(open(os.path.join(ROOT, rel)), 1):
            if re.search(r'ruby_box\(\s*f?"[^"]*P-clip', line):
                msgs.append(f"{rel}:{i}  raw P-clip box — use clip_on_block() (block + strap, >=18mm standoff)")
    return (not msgs, msgs)


def gate_pipe_supports() -> tuple[bool, list[str]]:
    """Water-model pipes are SUPPORTED and CONNECTED: every P-clip strap sits on a pipe (no clip
    left floating where a run jogged away), and no elbow has a leg too short for it (a collapsed
    elbow = the run no longer meets its port/fitting — the pump connections broke this way when
    the riser planes crowded the pump ports, 2026-11-18). Ratchet on pipe_elbow_allowlist.txt."""
    sys.path.insert(0, os.path.join(ROOT, "src", "models"))
    import check_pipe_supports
    msgs = check_pipe_supports.run()
    return (not msgs, msgs)


# ── Hand-typed money: a dollar figure outside a generated block is invisible to every other check
# (costs are deliberately not in facts.yml, and costing.py only checks the blocks it writes). Two
# layers: a GATE ratchet on the per-doc count, and a WARNING when a raw figure equals a value the
# cost model owns (it should be a costing placeholder). ──
_GEN_BLOCK = re.compile(r"<!-- BEGIN (\w+):([\w.+:-]+) -->.*?<!-- END \1:\2 -->", re.S)
_RAW_MONEY = re.compile(r"\$(\d[\d,]*)(?:\.\d+)?")

# Raw $ figures per published doc (outside generated blocks), 2026-11-20. RATCHET: a doc may only go
# DOWN. A new hand-typed figure must become a costing placeholder, or — if it is a sourced research
# quote with no model home — be added here deliberately. Lower a count when a pass removes figures.
_MONEY_RAW_BASELINE = {
    "alternative-process.md": 1, "chemistry-shopping-list.md": 4, "component-dimension-audit.md": 22, "container-report.md": 29,
    "container-transport-options.md": 120, "cost-analysis-report.md": 0, "electrical-report.md": 0,
    "film-plane-mechanism-report.md": 0, "funding-proposal.md": 9, 
    "lens-options.md": 25, "light-trap-selection.md": 0, "master-shopping-list.md": 4,
    "mini-tbs/mini-tbs.md": 6, "mini-tbs/mini-tbs-shopping-list.md": 75,
    "photosensitive-plane-options.md": 0, "process-comparison.md": 70,
    "project-cost-breakdown.md": 48, "tray-research.md": 12, "ventilation-report.md": 3,
    "weight-distribution-report.md": 0,
}


def _published_docs() -> list[str]:
    pub = open(os.path.join(ROOT, "scripts", "publish.sh"), encoding="utf-8").read()
    m = re.search(r"MD_FILES=\((.*?)\)", pub, re.DOTALL)
    files = set(re.findall(r'"([^"]+\.md)"', m.group(1))) if m else set()
    files.add("project-summary.md")
    return sorted(f for f in files if os.path.exists(os.path.join(ROOT, "docs", f)))


def _raw_money(rel: str) -> list[tuple[int, int]]:
    """(line, amount) for each $ figure outside generated blocks; block text is blanked, not
    removed, so line numbers stay true."""
    text = open(os.path.join(ROOT, "docs", rel), encoding="utf-8").read()
    text = _GEN_BLOCK.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    out = []
    for i, line in enumerate(text.split("\n"), 1):
        out += [(i, int(a.replace(",", ""))) for a in _RAW_MONEY.findall(line)]
    return out


def gate_money_ratchet() -> tuple[bool, list[str]]:
    issues = []
    for rel in _published_docs():
        n = len(_raw_money(rel))
        base = _MONEY_RAW_BASELINE.get(rel, 0)
        if n > base:
            issues.append(f"{rel}: {n} hand-typed $ figures (baseline {base}) — use a costing placeholder, "
                          f"or if it is a sourced quote with no model home raise _MONEY_RAW_BASELINE")
        elif n < base:
            issues.append(f"{rel}: {n} hand-typed $ figures, baseline {base} — lower _MONEY_RAW_BASELINE "
                          f"to {n} (ratchet down)")
    total = sum(len(_raw_money(r)) for r in _published_docs())
    return (not issues), (issues or [f"{total} hand-typed $ figures across published docs, none new"])


# Hand-typed $ figures that equal a cost-model value BY COINCIDENCE (reviewed 2026-11-20) — they
# price something the model doesn't own, so they stay hand-typed: (doc, amount) → why.
_MONEY_COINCIDENCE = {
    ("mini-tbs/mini-tbs-shopping-list.md", 165): "TBS-002 classroom kit total, not TBS-001",
    ("photosensitive-plane-options.md", 242): "alternative-process chemistry range",
    ("photosensitive-plane-options.md", 165): "alternative-process chemistry range",
    ("process-comparison.md", 280): "Kodak Dektol quote (silver-gelatin alternative)",
    ("chemistry-shopping-list.md", 930): "ferric ammonium citrate, 31 lb (traditional-formula reference)",
    ("process-comparison.md", 540): "Ilford Rapid Fixer run cost, 30 × 5L (silver-gelatin alternative)",
    ("component-dimension-audit.md", 830): "historical cost-breakdown 5b mid ($769→$830) in an audit note, not the GRP grating low",
    ("mini-tbs/mini-tbs-shopping-list.md", 124): "TBS-002 classroom kit total (low), not TBS-001 (= the reinforcing-plates low by chance)",
    ("project-cost-breakdown.md", 1175): "chassis + semi weekly rental low ($175 + $1,000), not the ventilation low",
    ("project-cost-breakdown.md", 250): "LA County parks filming permit, $250–$500 a day, not the optics low",
    ("process-comparison.md", 285): "gum pigment order, 6 × $47.50 (alternative process)",
    ("process-comparison.md", 110): "B&H silver nitrate estimate (alternative process), not the four-coat gum price",
    ("tray-research.md", 110): "tray material estimate, not the four-coat gum price",
    ("process-comparison.md", 142): "Chem-Impex ammonium dichromate unit quote $142.41 (alternative process)",
}


def warn_money_should_be_placeholder() -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, os.path.join(HERE, "costing.py"), "--money-values"],
                       capture_output=True, text=True)
    if r.returncode:
        return False, [f"costing.py --money-values failed: {r.stderr.strip()}"]
    owned = {int(v) for v in r.stdout.split() if int(v) % 100}   # round figures ($300, $1,200) match by coincidence
    issues = [f"{rel}:{ln} ${amt:,} equals a cost-model value — make it a costing placeholder"
              for rel in _published_docs() for ln, amt in _raw_money(rel)
              if amt in owned and (rel, amt) not in _MONEY_COINCIDENCE]
    return (not issues), (issues or [f"no hand-typed $ figure restates a cost-model value ({len(owned)} checked)"])


def gate_send_guard() -> tuple[bool, list[str]]:
    """Every SketchUp model generator's --send goes through sketchup_client.send_model(), which refuses to rebuild
    the live doc unless it IS that model (its title) — a send can never clobber another open model.  Fails any
    model generator (src/models/generate_*.py) that passes its model Ruby straight to send_ruby(), or that
    scripts a SketchUp model.save. Single-writer rule: the ONLY scripted .skp writer is src/models/resend_models.py
    (open → send → save → push → close, one model at a time, refusing a doc with unsaved changes); any other file
    under src/ that scripts a model.save fails."""
    import glob, re
    msgs = []
    writer = os.path.join(ROOT, "src", "models", "resend_models.py")
    for f in sorted(glob.glob(os.path.join(ROOT, "src", "**", "*.py"), recursive=True)):
        if f == writer or os.sep + "archive" + os.sep in f:
            continue
        gen = os.path.basename(f).startswith("generate_") and os.sep + "models" + os.sep in f
        for i, line in enumerate(open(f, encoding="utf-8"), 1):
            if gen and re.search(r"send_ruby\(\s*ruby\b", line):
                msgs.append(f"{os.path.relpath(f, ROOT)}:{i}  --send calls send_ruby(ruby) — use send_model(ruby) "
                            "(refuses unless the active SketchUp doc is this model)")
            if not line.lstrip().startswith("#") and re.search(r"\bm\.save\b|active_model\.save|model\.save\s*[(\"']", line):
                msgs.append(f"{os.path.relpath(f, ROOT)}:{i}  scripts a SketchUp model.save — the only scripted .skp writer is "
                            "src/models/resend_models.py (or the user's File>Save)")
    return (not msgs), (msgs or ["every model generator's --send goes through the send_model() title guard; only resend_models.py scripts a .skp save"])


def gate_label_leaders() -> tuple[bool, list[str]]:
    """Every 3D-model label leader goes through tbs_draw.leader_vec (offset x LEADER_SCALE, capped at LEADER_MAX), so
    leaders read the same length in every model.  Fails an add_text whose leader vector is built from raw mm()
    offsets.  CLICK hints (texts that start with CLICK) are on-screen instructions, not leaders, and stay as drawn."""
    import glob, re
    msgs = []
    for f in sorted(glob.glob(os.path.join(ROOT, "src", "models", "generate_*.py"))):
        lines = open(f, encoding="utf-8").read().splitlines()
        for i, line in enumerate(lines):
            if "add_text(" not in line or "CLICK" in line or "click_text" in line or "LICENSE" in line:
                continue
            span = " ".join(lines[i:i + 2])
            if "leader_vec" not in span and re.search(r"Vector3d\.new\(\{(draw\.)?mm\(|v = f'\[\{mm\(", " ".join(lines[max(0, i - 2):i + 2])):
                msgs.append(f"{os.path.relpath(f, ROOT)}:{i + 1}  label leader built from raw mm() — use draw.leader_vec(dx, dy, dz)")
    return (not msgs), (msgs or ["every model label leader goes through draw.leader_vec"])


def gate_power_panel_layout() -> tuple[bool, list[str]]:
    """The external power panel's face layout has ONE source (tbs_constants PP_*). The 3D model (generate_electrical_model)
    and both fabrication sheets (Electrical Sheets 6 + 8) must draw every device where those constants put it: builds
    the 3D panel in-process and compares each device center (±0.5mm), fails when the definition those sheets are cut from, or the
    sheets, stop reading a device's PP_*, and fails a sheet that re-types a layout literal instead of reading PP_* (how the three copies drifted apart before 2026-12-08)."""
    import re
    sys.path[:0] = [_MODELS]
    import tbs_constants as t
    import tbs_draw as d
    import generate_electrical_model as em
    got = {}
    ob, oc = d.ruby_box, d.ruby_cylinder
    def box(name, x, y, z, w, dd, h, *a, **k):
        got.setdefault(name, (x + w / 2, z + h / 2, w, h)); return ob(name, x, y, z, w, dd, h, *a, **k)
    def cyl(name, cx, cy, cz, r, h, *a, **k):
        got.setdefault(name, (cx, cz, 2 * r, 2 * r)); return oc(name, cx, cy, cz, r, h, *a, **k)
    d.ruby_box, d.ruby_cylinder = box, cyl
    try:
        em.external_panel()
    finally:
        d.ruby_box, d.ruby_cylinder = ob, oc
    X, Z, H = t.PWR_PANEL_X, t.PWR_PANEL_Z, t.PWR_PANEL_H
    ix, iz = X + t.PP_INLET[0], Z + t.PP_INLET[1]
    want = {"NEMA 5-15 shore inlet": (ix, iz), "NEMA inlet weatherproof cover": (ix, iz),
            "WR duplex outlet (Cct E cooler)": (X + t.PP_DUPLEX[0], Z + t.PP_DUPLEX[1]),
            "WR duplex in-use cover": (X + t.PP_DUPLEX[0], Z + t.PP_DUPLEX[1]),
            "E-stop button (red, 8382K265)": (X + t.PP_ESTOP_XY[0], Z + t.PP_ESTOP_XY[1])}
    for i, vf in enumerate(t.PP_MC4_VF):
        want[f"MC4 PV{i + 1} (+)"] = (X + t.PP_MC4_XS[0], Z + vf * H)
        want[f"MC4 PV{i + 1} (-)"] = (X + t.PP_MC4_XS[1], Z + vf * H)
    msgs = []
    for n, (wx, wz) in want.items():
        if n not in got:
            msgs.append(f"3D external panel draws no {n!r}")
        elif abs(got[n][0] - wx) > 0.5 or abs(got[n][1] - wz) > 0.5:
            msgs.append(f"3D {n!r} center ({got[n][0] - X:.1f}, {got[n][1] - Z:.1f}) != PP_* ({wx - X:.1f}, {wz - Z:.1f}) on the face")
    if {"NEMA inlet weatherproof cover", "WR duplex in-use cover"} <= got.keys():
        gap = (got["NEMA inlet weatherproof cover"][1] - got["NEMA inlet weatherproof cover"][3] / 2) - \
              (got["WR duplex in-use cover"][1] + got["WR duplex in-use cover"][3] / 2)
        if gap < t.PP_COVER_GAP - 0.5:
            msgs.append(f"inlet/outlet covers only {gap:.1f}mm apart (PP_COVER_GAP {t.PP_COVER_GAP}mm)")
    for f in ("electrical_def.py", "electrical_sheets_b.py"):              # the panel's definition, and Sheets 6 + 8 cut from it
        src = open(os.path.join(ROOT, "src", "cad", f), encoding="utf-8").read()
        msgs += [f"src/cad/{f} no longer reads {name} — place every device from PP_*"
                 for name in ("PP_INLET", "PP_DUPLEX", "PP_ESTOP_XY", "PP_MC4_XS", "PP_MC4_ZS") if not re.search(rf"\bt\.{name}\b", src)]
    src = open(os.path.join(ROOT, "src", "generators", "generate_electrical_diagram.py"), encoding="utf-8").read()
    for var in ("_MC4_X", "_NEMA_X", "_DUP_X", "_EST_X", "MC4_X", "NEMA_X", "DT_X", "ESTOP_X"):
        for m in re.finditer(rf"^\s*{var}\b[^=\n]*=\s*([^#\n]*)", src, re.M):
            if "PP_" not in m.group(1):
                msgs.append(f"generate_electrical_diagram.py sets {var} from a literal ({m.group(1).strip()[:40]}) — read it from PP_*")
    return (not msgs), (msgs or ["3D panel + Sheets 6/8 all draw the PP_* face layout"])


def gate_transport_swing() -> tuple[bool, list[str]]:
    """The hinged panel + drum bay swing SWING_LOCK_DEG inward for transport, but every model draws them deployed, so
    the clash checker never sees the swept volume. check_swing_sweep sweeps the swinging assembly (built in-process)
    and fails any FIXED near-wall part it passes through (transport-removed parts excluded by name), or any part in scope
    whose shape it can't read. It reads only the
    3D builders and tbs_constants, so a commit that stages neither skips the ~20s sweep."""
    if not any(f.startswith("src/models/") or f in ("src/generators/tbs_constants.py", "src/generators/dependencies.yml")
               for f in _staged()):
        return True, ["no model or constant staged — swing sweep not needed"]
    sys.path[:0] = [_MODELS]
    import check_swing_sweep as cs
    hits = cs.run(0.0)
    msgs = [f"transport swing passes through {name!r} ({comp}) — move it clear (python3 src/models/check_swing_sweep.py)"
            for comp, name, _ in hits]
    msgs += [f"swing sweep can't read {name!r} ({comp}) — teach check_swing_sweep._faces its shape" for comp, name in cs.unread_parts()]
    return (not msgs), (msgs or ["the 56-degree transport swing clears every fixed near-wall part"])


def gate_support_boards() -> tuple[bool, list[str]]:
    """The pump-run support boards are built from ONE list (corridor-panel support_board_specs()); the 2D sheets and the
    plywood cut sheet read it, and this checks parts.py's board / bracket / TEK / clip quantities still match it."""
    import generate_support_detail as sd
    probs = sd.check_support_boards()
    return (not probs), (probs or ["support boards: 3D spec, 2D sheets and parts.py agree"])


def gate_ibc_frame() -> tuple[bool, list[str]]:
    """The IBC frame's cut list (report §3.9, frame Sheet 7, plate schedule) and load figures (report §3.4/§3.5, Sheet 5)
    are generated: the cut list must match the 3D frame built in-process, and the ibcload: report blocks must be current."""
    import ibc_frame_cutlist as cl
    import ibc_frame_load as fl
    probs = list(cl.check_against_model())
    probs += [f"ibc-stacking-report ibcload:{k} is {st} — run ibc_frame_load.py --inject"
              for k, st in fl.inject_blocks(write=False) if st != "ok"]
    rep = open(cl.REPORT, encoding="utf-8").read()
    m = re.search(r"<!-- BEGIN cutlist -->\n(.*?)\n<!-- END cutlist -->", rep, re.S)
    if not m or m.group(1) != cl.render_md():
        probs.append("ibc-stacking-report cutlist block is stale — run ibc_frame_cutlist.py --inject")
    return (not probs), (probs or ["IBC frame: cut list == 3D model; cut-list + load blocks current"])


def gate_label_decimals() -> tuple[bool, list[str]]:
    """Every STAGED diagram generator is run with its dimension/leader calls hooked (check_dims.py): no label may print
    a length to more than one decimal — fabricated sizes are whole mm (or x.5), purchased stock is labelled by its
    inch size via tbs_drawing.fmt_mm / fmt_dia / fmt_stock (fractional-mm audit 2026-12-14)."""
    import check_dims
    staged = set(_git(["diff", "--cached", "--name-only"]).split())
    scripts = sorted(os.path.join(ROOT, f) for f in staged
                     if re.match(r"src/generators/generate_[\w]+\.py$", f) and os.path.exists(os.path.join(ROOT, f)))
    if not scripts:
        return True, ["no staged diagram generator"]
    dec, _span = check_dims.check(scripts)
    return (not dec), (dec or [f"{len(scripts)} staged generator(s): no label prints more than one decimal"])


def _inch_scope(rel: str) -> bool:
    return bool(re.fullmatch(r"src/generators/generate_\w+\.py", rel))


def _inch_scan_tree() -> dict:
    import check_dims
    out = {}
    for rel in _git(["ls-files", "src/generators"]).split():
        if _inch_scope(rel) and os.path.exists(os.path.join(ROOT, rel)):
            n = len(check_dims.inch_as_mm(open(os.path.join(ROOT, rel), encoding="utf-8").read()))
            if n:
                out[rel] = n
    return out


def gate_inch_stock_labels() -> tuple[bool, list[str]]:
    """Purchased imperial stock is labelled inch-first (fmt_stock / fmt_tube / fmt_in, mm in brackets); a label that
    prints an inch-stock constant through fmt_mm / fmt_dia / fmt_num may only fall, per staged generator (ratchet).
    A typed stock size with a fraction or decimal-inch wall and no unit (`1×1×3/16`, `2×2×0.120`) fails outright."""
    import check_dims
    files = sorted(f for f in _staged() if _inch_scope(f))
    if not files:
        return True, ["no staged diagram generator"]
    base = _ratchet_baselines().get("inch_as_mm", {})
    issues, lower = [], []
    for f in files:
        t = _index_text(f)
        if t is None:
            continue
        bare = check_dims.unitless_inch_stock(t)
        if bare:
            issues.append(f"{f}: {len(bare)} imperial stock size(s) with no unit (reads as mm under ALL DIMS IN mm) — add in:")
            issues += [f"    line {ln}: {g}" for ln, g in bare]
        hits = check_dims.inch_as_mm(t)
        b = base.get(f, 0)
        if len(hits) > b:
            issues.append(f"{f}: {len(hits)} inch-stock label(s) printed as mm (baseline {b}):")
            issues += [f"    line {ln}: {msg}" for ln, msg in hits]
        elif len(hits) < b:
            lower.append(f"{os.path.basename(f)} {b}→{len(hits)}")
    if issues:
        return False, issues + ["(per-file inch-stock label ratchet — see ratchet_baselines.json; list all: check_dims.py --inch)"]
    return True, [f"{len(files)} staged generator(s) at or below baseline"
                  + (f"; lock in the drop: python3 src/generators/lint.py --ratchet-baseline ({', '.join(lower)})" if lower else "")]


# ── One change reaches EVERY view of a part ──────────────────────────────────
# The recurring drift: each view (a 3D builder, every 2D sheet) holds its own typed-in numbers for a part, and a
# change reaches some copies but not others. Three safeguards (baselines in ratchet_baselines.json):
#   1. literal-geometry RATCHET — per file, the count of drawing calls fed a bare multi-digit literal only falls;
#   2. part → views registry (dependencies.yml `part_views:`) — a staged change to any view's def ships every
#      registered 2D view regenerated (gate); a 3D-only or 2D-only change warns;
#   3. purchased parts drawn in 3D carry modeled_const (a tbs_constants name) + an eng-specs/ datasheet (gap ratchet).
# Lower / admit baselines:  python3 src/generators/lint.py --ratchet-baseline [--admit <file>|purchased-part-gaps ...]
_RATCHET_FILE = os.path.join(HERE, "ratchet_baselines.json")
_PART_GAPS = "purchased-part-gaps"


def _ratchet_baselines() -> dict:
    import json
    try:
        return json.load(open(_RATCHET_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


_STAGED: list = []


def _staged() -> set:
    if not _STAGED:
        _STAGED.append(set(_git(["diff", "--cached", "--name-only", "--diff-filter=ACMR"]).split()))
    return _STAGED[0]


# 1 ── literal geometry: a drawing call whose numeric args hold a bare multi-digit literal is a typed-in copy of a
# dimension that a constant change can't reach. Counted per call (2D primitives + tbs_drawing helpers, every
# draw_*/ruby_* call); strings, f-strings, indexes, style keywords (lw, alpha, fontsize, zorder, offset…), 0/1/2,
# single-digit ints and unit/angle conventions (25.4, 90/180/270/360, 1000) never count.
_GEOM_CALLS = {"Rectangle", "Circle", "Polygon", "Arc", "Wedge", "Ellipse", "FancyBboxPatch", "FancyArrowPatch",
               "Line2D", "plot", "fill", "fill_between", "fill_betweenx", "hlines", "vlines", "axhline", "axvline",
               "arrow", "hatch_rect", "bolt_holes", "valve_ball", "valve_3way", "valve_check", "tilted_slab",
               "run_boxes", "leader", "annotate"}
_GEOM_NOT = {"draw_notes", "draw_notes_panel", "draw_legend", "draw_table"}
_GEOM_ARGS = {"draw_dim_h": (1, 2), "draw_dim_v": (2, 3), "leader": (1, 2), "annotate": (1,)}   # extents / tip only
_GEOM_KW = {"draw_dim_h": {"x1", "x2"}, "draw_dim_v": {"y1", "y2"}, "leader": {"x_tip", "y_tip"}, "annotate": {"xy"}}
_STYLE_KW = {"alpha", "lw", "linewidth", "linewidths", "fs", "fontsize", "size", "zorder", "z", "zo", "zb", "dpi",
             "ls", "linestyle", "color", "c", "fc", "ec", "facecolor", "edgecolor", "col", "pad", "ms", "markersize",
             "mew", "rotation", "fw", "fontweight", "hatch", "n", "segs", "segments", "sides", "offset",
             "text_offset", "head_width", "head_length", "mutation_scale", "capsize", "dashes", "font"}
_UNIT_LITS = {25.4, 90, 180, 270, 360, 1000}


def _geom_call(node) -> str | None:
    f = node.func
    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
    if not name or name in _GEOM_NOT or name.startswith("draw_sheet"):
        return None
    return name if (name in _GEOM_CALLS or name in _GEOM_ARGS or name.startswith(("draw_", "ruby_", "_ruby_"))) else None


def _is_geom_num(v) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    a = abs(v)
    return a not in _UNIT_LITS and (a >= 10 or (a > 2 and a != int(a)))


def _has_geom_lit(n, style) -> bool:
    if isinstance(n, ast.Constant):
        return _is_geom_num(n.value)
    if isinstance(n, (ast.JoinedStr, ast.Lambda)):
        return False
    if isinstance(n, ast.Subscript):
        return _has_geom_lit(n.value, style)
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
        return _has_geom_lit(n.left, style)
    if isinstance(n, ast.keyword):
        return n.arg not in style and _has_geom_lit(n.value, style)
    return any(_has_geom_lit(c, style) for c in ast.iter_child_nodes(n))


def _literal_geom_count(text: str) -> int:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return 0
    count = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not (name := _geom_call(node)):
            continue
        style = _STYLE_KW - {"z"} if name.startswith(("ruby_", "_ruby_")) else _STYLE_KW
        pos = _GEOM_ARGS.get(name)
        if pos is None:
            parts = list(node.args) + list(node.keywords)
        else:
            if name == "leader" and len(node.args) > 1 and isinstance(node.args[1], (ast.Tuple, ast.List)):
                pos = (1,)                                  # leader(ax, (x, y), (tx, ty), text): the tip tuple only
            parts = [node.args[i] for i in pos if i < len(node.args)] + \
                    [k.value for k in node.keywords if k.arg in _GEOM_KW.get(name, ())]
        if any(_has_geom_lit(p, style) for p in parts):
            count += 1
    return count


def _literal_scope(rel: str) -> bool:
    return bool(re.fullmatch(r"src/(generators|models)/[\w-]+\.py", rel)) and os.path.basename(rel) != "lint.py"


def _literal_scan_tree() -> dict:
    out = {}
    for rel in _git(["ls-files", "src/generators", "src/models"]).split():
        if _literal_scope(rel) and os.path.exists(os.path.join(ROOT, rel)):
            n = _literal_geom_count(open(os.path.join(ROOT, rel), encoding="utf-8").read())
            if n:
                out[rel] = n
    return out


def gate_literal_geometry() -> tuple[bool, list[str]]:
    files = sorted(f for f in _staged() if _literal_scope(f))
    if not files:
        return True, ["no staged generator/model"]
    base = _ratchet_baselines().get("literal_geometry", {})
    issues, lower = [], []
    for f in files:
        t = _index_text(f)
        if t is None:
            continue
        n, b = _literal_geom_count(t), base.get(f, 0)
        if n > b:
            issues.append(f"{f}: {n} drawing calls fed a bare multi-digit literal (baseline {b}) — draw the new geometry "
                          f"from tbs_constants" + ("" if f in base else
                          f"; a NEW file starts at 0 — admit it deliberately: lint.py --ratchet-baseline --admit {f}"))
        elif n < b:
            lower.append(f"{os.path.basename(f)} {b}→{n}")
    if issues:
        return False, issues + ["(per-file literal-geometry ratchet — see ratchet_baselines.json)"]
    return True, [f"{len(files)} staged generator/model file(s) at or below baseline"
                  + (f"; lock in the drop: python3 src/generators/lint.py --ratchet-baseline ({', '.join(lower)})" if lower else "")]


# 2 ── part → views registry. A staged hunk inside a registered def (3D builder or 2D sheet) touches the part.
def _def_spans(text: str) -> list:
    return [(n.name, n.decorator_list[0].lineno if n.decorator_list else n.lineno, n.end_lineno)
            for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


_TOUCHED: dict = {}


def _staged_touched_defs(path: str) -> set:
    """Names of every def (incl. enclosing defs) that a staged hunk of `path` falls inside — new side from the index,
    old side from HEAD, so an edit, an insertion and a deletion all count."""
    if path in _TOUCHED:
        return _TOUCHED[path]
    old_r, new_r = [], []
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", _git(["diff", "--cached", "-U0", "--", path]), re.M):
        a, b, c, d = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
        if b:
            old_r.append((a, a + b - 1))
        new_r.append((c, c + d - 1) if d else (c, c + 1))
    head = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True, cwd=ROOT)
    hit = set()
    for text, ranges in ((_index_text(path), new_r), (head.stdout if head.returncode == 0 else None, old_r)):
        if not text or not ranges:
            continue
        try:
            spans = _def_spans(text)
        except SyntaxError:
            continue
        hit |= {nm for nm, s, e in spans for lo, hi in ranges if s <= hi and lo <= e}
    _TOUCHED[path] = hit
    return hit


def _ref_touched(ref: str) -> bool:
    path, _, fn = ref.partition("::")
    return path in _staged() and fn in _staged_touched_defs(path)


def _part_views_problems(deps) -> list[str]:
    """Registry rot: every listed file/def/PNG/report must exist and each PNG must be a declared output of one of
    the part's sheet generators — so renaming a sheet def or a PNG can't silently drop a view from the gate."""
    probs, defs = [], {}
    png_gen = {o: e["script"] for e in deps.ENTRIES.values() if e["kind"] == "generator" for o in e["outputs"]}
    for part, pv in deps.PART_VIEWS.items():
        for ref in pv["builders"] + pv["sheets"]:
            path, _, fn = ref.partition("::")
            if path not in defs:
                try:
                    defs[path] = {n for n, _s, _e in _def_spans(open(os.path.join(ROOT, path), encoding="utf-8").read())}
                except (OSError, SyntaxError):
                    defs[path] = None
            if defs[path] is None:
                probs.append(f"part_views {part}: {path} missing or unparsable")
            elif fn not in defs[path]:
                probs.append(f"part_views {part}: {path} defines no {fn}()")
        gens = {_sheet_script(r.partition("::")[0]) for r in pv["sheets"]}
        for png in pv["pngs"]:
            if png_gen.get(png) not in gens:
                probs.append(f"part_views {part}: {png} is not a declared output of its sheet generator(s) in dependencies.yml")
        if not pv["builders"] or not pv["pngs"]:
            probs.append(f"part_views {part}: needs at least one builder and one PNG")
        if pv["report"] and not os.path.exists(os.path.join(ROOT, pv["report"])):
            probs.append(f"part_views {part}: report {pv['report']} does not exist")
    return probs


def _regen_vs_index(scr: str, pngs: list[str], cache: dict) -> list[str]:
    """`pngs` (written by `scr`) that differ from their INDEX blob when `scr` is regenerated into a temp dir — the
    missing-cascade byte-diff, but against what the commit will hold. One regeneration per script per run."""
    import tempfile
    if scr not in cache:
        td = tempfile.mkdtemp(prefix="tbs-views-")
        cmd, env = _draw(scr, td)
        r = subprocess.run(cmd, capture_output=True, cwd=ROOT, env=env)
        cache[scr] = td if r.returncode == 0 else None
    td = cache[scr]
    if td is None:
        return list(pngs)
    stale = []
    for o in pngs:
        fresh = os.path.join(td, os.path.basename(o))
        idx = subprocess.run(["git", "show", f":{o}"], capture_output=True, cwd=ROOT).stdout
        if not os.path.exists(fresh) or open(fresh, "rb").read() != idx:
            stale.append(o)
    return stale


def _prefetch_regens(deps, png_gen: dict, cache: dict) -> None:
    """Run, concurrently, every generator the part-views gate will need (one temp dir each), so the serial loop below
    only compares bytes. Same result as regenerating one script at a time — the scripts are independent."""
    import tempfile
    need = set()
    for pv in deps.PART_VIEWS.values():
        if any(_ref_touched(r) for r in pv["builders"] + pv["sheets"]):
            need |= {png_gen[p] for p in pv["pngs"] if p not in _staged() and png_gen.get(p)}
    procs = {}
    for scr in sorted(need - set(cache)):
        td = tempfile.mkdtemp(prefix="tbs-views-")
        cmd, env = _draw(scr, td)
        procs[scr] = (td, subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env))
    for scr, (td, pr) in procs.items():
        cache[scr] = td if pr.wait() == 0 else None


def gate_part_views() -> tuple[bool, list[str]]:
    import shutil
    deps = _deps()
    issues = _part_views_problems(deps)
    png_gen = {o: e["script"] for e in deps.ENTRIES.values() if e["kind"] == "generator" for o in e["outputs"]}
    cache, moved = {}, []
    try:
        _prefetch_regens(deps, png_gen, cache)
        for part, pv in sorted(deps.PART_VIEWS.items()):
            trig = [r.replace("src/models/", "").replace("src/generators/", "") for r in pv["builders"] + pv["sheets"]
                    if _ref_touched(r)]
            if not trig:
                continue
            moved.append(part)
            unstaged = [p for p in pv["pngs"] if p not in _staged()]
            by_gen: dict = {}
            for p in unstaged:
                by_gen.setdefault(png_gen.get(p), []).append(p)
            for scr, pngs in sorted(by_gen.items(), key=lambda kv: str(kv[0])):
                for p in (_regen_vs_index(scr, pngs, cache) if scr else pngs):
                    issues.append(f"{part}: {', '.join(trig)} changed — {p} differs when regenerated; "
                                  f"regenerate + stage it (every view of the part moves in the same commit)")
    finally:
        for td in cache.values():
            if td:
                shutil.rmtree(td, ignore_errors=True)
    if issues:
        return False, issues
    return True, [f"{len(deps.PART_VIEWS)} registered parts; " +
                  (f"views of {', '.join(moved)} staged or byte-identical" if moved else "none touched by the staged change")]


def warn_one_sided_part_change() -> tuple[bool, list[str]]:
    """check_consistency CHECK C on the staged change: a registered part whose 3D builder moved but none of its 2D
    sheet defs did (or the reverse) is the classic 'updated one side' drift."""
    deps = _deps()
    issues = []
    for part, pv in sorted(deps.PART_VIEWS.items()):
        d3 = [r.partition("::")[2] for r in pv["builders"] if _ref_touched(r)]
        d2 = [r.partition("::")[2] for r in pv["sheets"] if _ref_touched(r)]
        if d3 and not d2:
            issues.append(f"{part}: 3D {', '.join(d3)} changed but no 2D view "
                          f"({', '.join(r.partition('::')[2] for r in pv['sheets'])}) — update them too, or confirm unaffected")
        elif d2 and not d3:
            issues.append(f"{part}: 2D {', '.join(d2)} changed but not the 3D builder "
                          f"({', '.join(r.partition('::')[2] for r in pv['builders'])}) — update it too, or confirm unaffected")
    return (not issues), (issues or ["no registered part changed on one side only"])


# 3 ── purchased parts drawn in 3D: the model must size them from a constant (modeled_const) checked against the
# vendor datasheet on file (eng-specs/, gitignored — absent locally = unverifiable, not a gap).
_GAPS: list = []


def _purchased_part_gaps() -> tuple[list[str], int]:
    if _GAPS:
        return _GAPS[0]
    import glob
    sys.path.insert(0, HERE)
    import parts
    import tbs_constants as K
    names = {n for n in dir(K) if n.isupper()}
    model_src = "\n".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(_MODELS, "*.py")))
    have_specs = os.path.isdir(os.path.join(ROOT, "eng-specs"))
    gaps, unverified, seen = [], 0, set()
    for p in parts.PARTS:
        if not (p.part_no and p.supplier) or p.key in seen:
            continue
        if not (p.modeled_const or (len(p.part_no) >= 5 and p.part_no in model_src)):
            continue
        seen.add(p.key)
        tag = f"{p.key} ({p.part_no})"
        toks = re.findall(r"\b[A-Z][A-Z0-9_]{2,}\*?", p.modeled_const)
        if not p.modeled_const:
            gaps.append(f"{tag}: drawn in 3D but no modeled_const")
        elif not any(t in names or (t.endswith("*") and any(n.startswith(t[:-1]) for n in names)) for t in toks):
            gaps.append(f"{tag}: modeled_const {p.modeled_const!r} names no tbs_constants value")
        if p.datasheet.strip().lower().startswith(("listing:", "none published:")):
            continue                                           # vendor publishes dims only on its listing, or no sheet at all — recorded, not a gap
        files = [x.strip() for x in re.split(r"\s+\+\s+|;\s*", p.datasheet.strip()) if x.strip()]
        if not files or not files[0].startswith("eng-specs/"):
            gaps.append(f"{tag}: datasheet {p.datasheet!r} is not a file under eng-specs/")
        elif not have_specs:
            unverified += 1
        else:
            missing = [f for f in files if not os.path.exists(os.path.join(ROOT, f if f.startswith("eng-specs/") else "eng-specs/" + f))]
            if missing:
                gaps.append(f"{tag}: datasheet file(s) not in eng-specs/: {', '.join(missing)}")
    _GAPS.append((gaps, unverified))
    return gaps, unverified


def gate_purchased_part_gaps() -> tuple[bool, list[str]]:
    try:
        gaps, unverified = _purchased_part_gaps()
    except Exception as e:                                     # parts.py mid-edit must not mask the other gates
        return False, [f"could not load the parts registry: {e}"]
    base = _ratchet_baselines().get(_PART_GAPS, 0)
    note = f" ({unverified} datasheet(s) unverifiable — eng-specs/ absent)" if unverified else ""
    if len(gaps) > base:
        return False, [f"{len(gaps)} purchased-part gaps (baseline {base}) — a part drawn in 3D needs modeled_const "
                       f"(a tbs_constants name) + datasheet=eng-specs/<file>; the list is under the matching warning{note}"]
    return True, [f"{len(gaps)} purchased-part gaps, baseline {base}{note}"
                  + ("; lock in the drop: python3 src/generators/lint.py --ratchet-baseline" if len(gaps) < base else "")]


def warn_purchased_part_gaps() -> tuple[bool, list[str]]:
    try:
        gaps, unverified = _purchased_part_gaps()
    except Exception as e:
        return False, [f"could not load the parts registry: {e}"]
    tail = [f"({unverified} datasheet(s) not checked — eng-specs/ absent locally)"] if unverified else []
    return (not gaps), ((gaps + tail) or ["every purchased part drawn in 3D carries modeled_const + an eng-specs/ datasheet"])


# 4 ── fasteners drawn at catalog size: every ruby_bolt / ruby_flat_head call in a model names its part
# (spec="<part_no>", a key of tbs_constants.FASTENERS) so head, nut and washers are drawn to the vendor drawing; the
# count of calls that don't only goes down.
_FASTENER_NO_SPEC = "fastener-no-spec"
_FASTENER_EMITTERS = {"ruby_bolt", "ruby_flat_head"}


def _fastener_no_spec() -> list[str]:
    import glob
    out = []
    for path in sorted(glob.glob(os.path.join(_MODELS, "*.py"))):
        if os.path.basename(path) == "tbs_draw.py":
            continue
        try:
            tree = ast.parse(open(path, encoding="utf-8").read())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            nm = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if nm in _FASTENER_EMITTERS and not any(k.arg == "spec" for k in node.keywords):
                out.append(f"{os.path.relpath(path, ROOT)}:{node.lineno} {nm}")
    return out


def gate_fastener_specs() -> tuple[bool, list[str]]:
    n, base = len(_fastener_no_spec()), _ratchet_baselines().get(_FASTENER_NO_SPEC)
    if base is None:
        return True, [f"{n} fasteners drawn without a catalog spec (no baseline yet — lint.py --ratchet-baseline)"]
    if n > base:
        return False, [f"{n} fasteners drawn without a catalog spec (baseline {base}) — give the new ruby_bolt / "
                       f"ruby_flat_head spec=\"<part_no>\" (a tbs_constants.FASTENERS key, read off its eng-specs drawing)"]
    return True, [f"{n} fasteners drawn without a catalog spec, baseline {base}"
                  + ("; lock in the drop: python3 src/generators/lint.py --ratchet-baseline" if n < base else "")]


def warn_fastener_specs() -> tuple[bool, list[str]]:
    miss = _fastener_no_spec()
    return (not miss), (miss or ["every drawn fastener names its catalog part"])


def _ratchet_baseline_cmd(admit: list[str]) -> int:
    """Lower every ratchet to today's count (never raises); `--admit` sets the named files (or purchased-part-gaps)
    to their current count — a deliberate raise or a new file, to be justified in the commit."""
    import json
    d = _ratchet_baselines()
    old, cur = d.get("literal_geometry", {}), _literal_scan_tree()
    seed = "literal_geometry" not in d
    new = {}
    for f, n in cur.items():
        if seed or f in admit:
            new[f] = n
        elif f in old:
            new[f] = min(n, old[f])
    for f in sorted(set(old) | set(new)):
        if old.get(f) != new.get(f):
            print(f"  literal_geometry  {f}: {old.get(f, 0)} → {new.get(f, 0)}")
    gaps = len(_purchased_part_gaps()[0])
    pg = gaps if (_PART_GAPS in admit or _PART_GAPS not in d) else min(gaps, d[_PART_GAPS])
    if pg != d.get(_PART_GAPS):
        print(f"  {_PART_GAPS}: {d.get(_PART_GAPS, '-')} → {pg}")
    old_i, cur_i = d.get("inch_as_mm", {}), _inch_scan_tree()
    seed_i = "inch_as_mm" not in d
    new_i = {f: (n if (seed_i or f in admit) else min(n, old_i[f])) for f, n in cur_i.items() if seed_i or f in admit or f in old_i}
    for f in sorted(set(old_i) | set(new_i)):
        if old_i.get(f) != new_i.get(f):
            print(f"  inch_as_mm  {f}: {old_i.get(f, 0)} → {new_i.get(f, 0)}")
    fs = len(_fastener_no_spec())
    fns = fs if (_FASTENER_NO_SPEC in admit or _FASTENER_NO_SPEC not in d) else min(fs, d[_FASTENER_NO_SPEC])
    if fns != d.get(_FASTENER_NO_SPEC):
        print(f"  {_FASTENER_NO_SPEC}: {d.get(_FASTENER_NO_SPEC, '-')} → {fns}")
    d[_FASTENER_NO_SPEC] = fns
    d["literal_geometry"], d[_PART_GAPS], d["inch_as_mm"] = new, pg, new_i
    with open(_RATCHET_FILE, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {os.path.relpath(_RATCHET_FILE, ROOT)} — {len(new)} files, {sum(new.values())} literal-geometry calls; "
          f"{pg} purchased-part gaps")
    return 0


GATES = [
    ("diagrams authored in mm (no canvas scale factor)", gate_diagram_mm_native),
    ("model --send only into its own SketchUp doc; .skp saved only by resend_models.py", gate_send_guard),
    ("3D model label leaders via draw.leader_vec", gate_label_leaders),
    ("water pipes: fluid colors + clips on standoff blocks", gate_pipe_fluid_colors),
    ("water pipes supported + connected (no floating clip, no collapsed elbow)", gate_pipe_supports),
    ("license headers on every .py/.rb/.md", gate_license_headers),
    ("Alternative Process procedure (generated from the Operating Manual + change file)", gate_alt_procedure),
    ("Operating Manual step references point at the step they were written for", gate_step_refs),
    ("film-plane pose tables (generated from the constants)", gate_film_poses),
    ("optics tables (generated from the constants)", gate_optics_tables),
    ("costing reconciliation", gate_costing),
    ("costing doc-blocks (generated == doc)", gate_blocks),
    ("fact placeholders (generated == doc)", gate_fact_blocks),
    ("energy doc-blocks (generated == doc)", gate_energy_blocks),
    ("weight doc-blocks (generated == doc)", gate_weight_blocks),
    ("walkway load + fastener/weld blocks (generated == doc)", gate_walkway_load_blocks),
    ("hinged-panel movable-weight table (generated == doc)", gate_movable_weight_blocks),
    ("dependency-map registry (generated == doc)", gate_depmap_blocks),
    ("parts doc-blocks (generated == doc)", gate_parts_blocks),
    ("section totals reconcile with parts registry (source of record)", gate_registry_reconcile),
    ("report editorial gates (American spelling, sources hyperlinked)", gate_editorial),
    ("plumbing routing change ships a refreshed interference report", gate_interference_report),
    ("no pipe/cable hanging in free air (unsupported span > 500mm, via interference report)", gate_unsupported_spans),
    ("no new pipe or cable through another part (via interference report)", gate_cables_through_parts),
    ("no new part through another part (via interference report)", gate_parts_through_parts),
    ("no NEW cross-file duplicate geometry emitter (ratchet)", gate_emitter_dups),
    ("overview defines no re-grown owned builder (aggregation ratchet)", gate_overview_aggregation),
    ("every subsystem part is in overview + construction (default-include)", gate_aggregate_parts),
    ("no part runs through another, any material (check_solid_clash, triaged)", gate_solid_clash),
    ("hand-typed money only goes down (raw $ ratchet)", gate_money_ratchet),
    ("external power panel face layout: 3D + Sheets 6/8 == PP_* (one source)", gate_power_panel_layout),
    ("transport swing (hinged panel + drum, 56 deg) clears fixed near-wall parts", gate_transport_swing),
    ("pump-run support boards: 3D spec == 2D sheets == parts.py quantities", gate_support_boards),
    ("IBC frame: cut list == 3D model, load blocks current", gate_ibc_frame),
    ("drawing labels: no length printed to more than one decimal (staged generators)", gate_label_decimals),
    ("no NEW typed-in geometry literal in a drawing call (per-file ratchet)", gate_literal_geometry),
    ("purchased inch stock labelled inch-first, not as mm (per-file ratchet)", gate_inch_stock_labels),
    ("part views move together: every registered 2D view staged or byte-identical", gate_part_views),
    ("purchased parts drawn in 3D: modeled_const + datasheet gaps only go down (ratchet)", gate_purchased_part_gaps),
    ("fasteners drawn without a catalog spec only go down (ratchet)", gate_fastener_specs),
]
WARNINGS = [
    ("facts-registry agreement", warn_facts),
    ("hand-typed $ that equals a cost-model value (should be a placeholder)", warn_money_should_be_placeholder),
    ("editorial-review list covers every published doc", warn_editorial_list),
    ("all-diagrams gallery covers every generated diagram PNG", warn_gallery_coverage),
    ("parts registry reconciles with costing (migrated systems)", warn_parts_reconcile),
    ("parts identity (SKU matches supplier + has URL)", warn_parts_identity),
    ("dependencies.yml valid (script→output map matches reality)", warn_deps_valid),
    ("web 3D models (docs/models3d) match their generator", warn_web_models),
    ("table arithmetic (TOTAL = sum of column)", warn_arithmetic),
    ("missing cascade (constant changed, outputs not regenerated)", warn_missing_cascade),
    ("hardwired literal in staged file (should reference a constant)", warn_hardwired_literals),
    ("duplicated geometry in sync (staged emitters)", warn_duplication),
    ("unused imports in generators/models (check_unused_imports --fix)", warn_unused_imports),
    ("optional dep guards use except ImportError (arch/ABI-safe)", warn_narrow_dep_guard),
    ("no local redefinition of a tbs_constants palette color/FONT/BG", warn_local_palette_redef),
    ("grip-bolt orientation/grip flags triaged (--bolts, via interference report)", warn_open_bolt_flags),
    ("clashes waiting for a decision (via interference report)", warn_clashes_waiting),
    ("no solid inside a plywood backing (via interference report)", warn_ply_intrusions),
    ("one-sided part change (registered part: 3D builder vs 2D sheets)", warn_one_sided_part_change),
    ("purchased parts drawn in 3D: modeled_const + eng-specs datasheet", warn_purchased_part_gaps),
    ("fasteners drawn without a catalog spec (tbs_constants.FASTENERS)", warn_fastener_specs),
]


def _run(checks):
    failed = []
    for name, fn in checks:
        ok, msgs = fn()
        print(f"  [{'OK  ' if ok else 'FAIL'}] {name}")
        if not ok:
            failed.append(name)
            for m in msgs:
                for line in str(m).splitlines():
                    print("         " + line)
    return failed


def _literals_report() -> int:
    """Full-repo backlog scan (on demand) — every generator/model, not just staged files."""
    issues = _scan_hardwired(_scan_files())
    high = [m for m in issues if "[HIGH]" in m]
    maybe = [m for m in issues if "[maybe]" in m]
    print(f"Hardwired-literal scan — {len(high)} HIGH (re-declarations) + {len(maybe)} maybe:\n")
    for m in high + maybe:
        print("  " + m)
    if not issues:
        print("  none — no generator/model literal matches a tbs_constants value")
    return 0


def _duplication_report() -> int:
    """Full on-demand run — checks every known duplicated-geometry pair, regardless of staging."""
    print("Duplicated-geometry equality — calling both emitters, comparing what they build:\n")
    any_drift = False
    for label, fn, _files, _warn, accepted in _DUP_PAIRS:
        issues = _duplication_findings([(label, fn)])
        if not issues:
            print(f"  ✓ {label}: in sync")
        elif accepted:
            print(f"  ≈ {label}: EXPECTED difference — {accepted}")
            for m in issues:
                print("      " + m.split(': ', 1)[1])
        else:
            any_drift = True
            print(f"  ✗ {label}: DRIFT")
            for m in issues:
                print("      " + m.split(': ', 1)[1])
    print("\n✗ unexpected drift found" if any_drift else "\nno unexpected drift (accepted differences noted above)")
    return 0


def _cascade_report(const: str) -> int:
    """Computed replacement for the old component-dependency-map.md §4 table: given a constant,
    list the scripts that read it (grep) and the outputs each writes (dependencies.yml)."""
    deps = _deps()
    cons = _grep_consumers(const)
    print(f"`{const}` is read by {len(cons)} script(s) — re-run these and stage their outputs:\n")
    rest = []
    for scr in cons:
        e = deps.for_script(scr)
        if not e:
            rest.append(scr)
            continue
        print(f"  {scr}")
        for o in e["outputs"]:
            print(f"      → {o}")
    web = [f for f in rest if f.startswith("src/cad/") and f.endswith("_web.py")]
    if web:
        print("\n  3D models on the site, rebuilt with cad/viewer.py <model> --site: " + ", ".join(web))
    if set(rest) - set(web):
        print("\n  read it too, with no registered output of their own: " + ", ".join(f for f in rest if f not in web))
    if not cons:
        print("  (no src/ script references this constant — doc-only or unused)")
    return 0


def _verify_all_report(diagrams: bool) -> int:
    """Staging-INDEPENDENT full sweep — the automated version of a manual regenerate-everything.
    `warn_missing_cascade` only diffs the STAGED tree, so a constant committed WITHOUT its full cascade
    regenerated slips through (its stale outputs are byte-clean vs HEAD). This regenerates every
    registered output and byte-compares vs the working tree, catching committed-stale. Models (.rb,
    deterministic Ruby) give a clean signal and are ALWAYS checked; PNGs (opt-in `--diagrams`) are noisier
    (matplotlib/env render drift) so they're reported separately and never block. Model .rb are
    regenerated IN PLACE (their path can't be redirected like TBS_DIAGRAMS_DIR), so a stale .rb is left
    freshly regenerated — review + commit it + re-send the .skp. Run on a CLEAN tree (pre-merge / publish)."""
    deps = _deps()
    print("Full-sweep output verification (staging-independent) — regenerating every registered output:\n")

    # ── models: regenerate each .rb (--save, offline) and hash-compare its canonical form (identity
    #    stripped, floats normalized) vs the dependencies.yml source_hash — the manifest that REPLACED
    #    the committed .rb as the .skp drift tripwire. A mismatch = the saved .skp is stale vs source →
    #    regenerate + re-send + `manifest.py --update`. (.rb are gitignored; nothing to git-diff.) ──
    sys.path.insert(0, HERE)
    import manifest  # noqa: E402
    names = manifest.model_names()
    print(f"  Models ({len(names)}):")
    fails, stale_hash = [], []
    for n in names:
        try:
            got = manifest.compute(n)
        except SystemExit as ex:
            print(f"    ERR   {n}: {ex}")
            fails.append(n)
            continue
        stored = deps.ENTRIES[n].get("source_hash", "")
        bad = (got != stored)
        print(f"    {'STALE' if bad else 'ok   '} {n}")
        if bad:
            stale_hash.append((n, stored, got))

    # ── diagrams (opt-in): regenerate each generator to a temp DIAGRAMS_DIR, byte-compare PNGs ──
    stale_png = []
    if diagrams:
        gen = sorted((n, e) for n, e in deps.ENTRIES.items()
                     if any(o.endswith((".png", ".svg")) for o in e["outputs"]))
        print(f"\n  Diagrams ({len(gen)}) — env/render drift is expected noise:")
        for n, e in gen:
            d = _regen_diff(e["script"], [o for o in e["outputs"] if o.endswith((".png", ".svg"))])
            stale_png += d
            print(f"    {'STALE' if d else 'ok   '} {os.path.basename(e['script'])}")

    print()
    if fails:
        print(f"  ✗ {len(fails)} model(s) FAILED to regenerate: {', '.join(fails)}")
    if stale_hash:
        print(f"  ✗ {len(stale_hash)} STALE model(s) — source_hash != dependencies.yml "
              f"(re-send the .skp, then `manifest.py --update`):")
        for n, stored, got in stale_hash:
            print(f"      {n}: stored {stored[:22]}… computed {got[:22]}…")
    if diagrams and stale_png:
        print(f"  ⚠ {len(stale_png)} diagram(s) differ (triage: real geometry change vs env/render drift):")
        for f in sorted(set(stale_png)):
            print(f"      {f}")
    if not (fails or stale_hash or stale_png):
        print("  ✓ all registered outputs are up to date" + (" (models + diagrams)" if diagrams else " (models)"))
    return 1 if (fails or stale_hash) else 0   # models block; diagram drift is advisory


def main() -> int:
    if "--literals" in sys.argv:
        return _literals_report()
    if "--duplication" in sys.argv:
        return _duplication_report()
    if "--cascade" in sys.argv:
        i = sys.argv.index("--cascade")
        if i + 1 >= len(sys.argv):
            print("usage: lint.py --cascade <CONSTANT_NAME>")
            return 2
        return _cascade_report(sys.argv[i + 1])
    if "--ratchet-baseline" in sys.argv:
        i = sys.argv.index("--admit") if "--admit" in sys.argv else len(sys.argv)
        return _ratchet_baseline_cmd(sys.argv[i + 1:])
    if "--verify-all" in sys.argv:
        return _verify_all_report("--diagrams" in sys.argv)
    if "--verify-web" in sys.argv:
        ok, lines = warn_web_models()
        print("\n".join(lines))
        return 0 if ok else 1
    print("TBS-001 drift linter — GATES (block on failure):")
    gate_fail = _run(GATES)
    print("\nTBS-001 drift linter — WARNINGS (advisory):")
    warn_fail = _run(WARNINGS)

    if gate_fail:
        print(f"\n✗ {len(gate_fail)} gate(s) failed: {', '.join(gate_fail)}")
        print("  Commit blocked. Fix the drift, or bypass with: git commit --no-verify")
        return 1
    if warn_fail:
        print(f"\n⚠ {len(warn_fail)} warning(s) — review the drift candidates above (commit allowed).")
    else:
        print("\n✓ all drift checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
