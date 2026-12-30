#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Drawing-label number check: runs a diagram generator with draw_dim_h / draw_dim_v / leader hooked (nothing is
saved) and reports
  • DECIMALS — a dimension or leader label printing a length to more than one decimal (use tbs_drawing.fmt_mm /
    fmt_dia / fmt_stock — whole mm or x.5 for fabricated sizes, the inch size for purchased stock);
  • INCH — (static, --inch) a label that prints an inch-stock constant (a 1/16in multiple that isn't a whole mm, e.g. 12.7,
    7.94, 38.1) through fmt_mm / fmt_dia / fmt_num instead of inch-first (fmt_stock / fmt_tube / fmt_in) — purchased
    imperial stock reads as the size the shop orders, the mm in brackets;
  • SPAN — a dimension whose label disagrees with the length it is drawn across by more than 0.6mm (a typed number
    that has drifted from the geometry). Views drawn at a scale other than 1:1 legitimately differ, so SPAN is
    advisory; DECIMALS is the gate.
    python3 src/generators/check_dims.py src/generators/generate_x.py [...]   # report; exit 1 on DECIMALS
    python3 src/generators/check_dims.py --inch [generate_x.py ...]          # list INCH labels (default: every generator)
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_RUNNER = r'''
import sys, os, runpy, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.figure as mf, matplotlib.pyplot as plt
mf.Figure.savefig = lambda self, *a, **k: None
plt.savefig = lambda *a, **k: None
_SCRIPT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(_SCRIPT))
import tbs_drawing as td
recs = []
def site():
    fr = sys._getframe(2)
    while fr:
        fn = fr.f_code.co_filename
        if fn == _SCRIPT:
            return fr.f_lineno
        fr = fr.f_back
    return 0
oh, ov, ol = td.draw_dim_h, td.draw_dim_v, td.leader
def h(ax, x1, x2, y, label, *a, **k):
    recs.append(("dim", float(abs(x2 - x1)), str(label), site())); return oh(ax, x1, x2, y, label, *a, **k)
def v(ax, x, y1, y2, label, *a, **k):
    recs.append(("dim", float(abs(y2 - y1)), str(label), site())); return ov(ax, x, y1, y2, label, *a, **k)
def l(ax, x1, y1, x2, y2, label, *a, **k):
    recs.append(("leader", None, str(label), site())); return ol(ax, x1, y1, x2, y2, label, *a, **k)
td.draw_dim_h, td.draw_dim_v, td.leader = h, v, l
script = _SCRIPT; sys.argv = [script]
try:
    runpy.run_path(script, run_name="__main__")
except SystemExit:
    pass
print("@@RECS@@" + json.dumps(recs))
'''
_TWO_DEC = re.compile(r"(Ø)?(?<![\d.])(\d+\.\d{2,})\s*(mm|in\b|m\b|°|%|kg|N\b|kN|MPa|W\b|A\b|V\b|lb|ft|s\b|bar)?")
_FIRST_MM = re.compile(r"^\s*~?≈?\s*(\d+(?:\.\d)?)\s*mm\b")


# Only matplotlib's saving is blocked, so a script that draws no sheet (the brochure, its 3D pictures) would overwrite its real output.
_DRAWS = re.compile(r"^\s*(?:import|from)\s+(?:matplotlib|tbs_drawing|generate_)", re.M)


def scan(script: str) -> tuple[list[str], list[str]]:
    """(decimals problems, span warnings) for one generator."""
    script = os.path.abspath(script)
    if not _DRAWS.search(open(script, encoding="utf-8").read()):
        return [], []
    out = subprocess.run([sys.executable, "-c", _RUNNER, script], capture_output=True, text=True, cwd=_HERE, timeout=600)
    m = re.search(r"@@RECS@@(.*)$", out.stdout, re.M)
    if not m:
        return [f"{os.path.basename(script)}: could not run ({(out.stderr or out.stdout).strip().splitlines()[-1:]})"], []
    name = os.path.basename(script)
    dec, span = [], []
    for kind, length, label, line in json.loads(m.group(1)):
        if re.search(r"\b(DIN|ISO|ANSI|ASME)\b", label):
            continue                              # a standard's own dimension (e.g. the DIN 471 groove 2.65) keeps its precision
        for dia, num, unit in _TWO_DEC.findall(label):
            if dia:
                if float(num) < 3:                # optical sizes (the Ø2.15 pinhole) keep their precision
                    continue
            elif unit != "mm" and not (kind == "dim" and not unit):
                continue                          # inch stock, angles, loads, metres… are not mm lengths
            dec.append(f"{name}:{line} {kind} label {label!r} prints {num} — use fmt_mm / fmt_dia / fmt_stock")
            break
        if kind == "dim" and length is not None:
            f = _FIRST_MM.match(label)
            if f and abs(float(f.group(1)) - length) > 0.6:
                span.append(f"{name}:{line} dim {label!r} drawn across {length:.2f}")
    return dec, span


_SIXTEENTH = 25.4 / 16
# constants that happen to be 1/16in multiples but aren't purchased imperial stock (a metric container sheet, a position)
_NOT_STOCK = {"CONTAINER_WALL_SHEET_T", "SPRAY_CHEEK_BOLT_EDGE", "CPANEL_Z0", "FP_SADDLE_RAIL_END", "PROC_TRAY_SHIM_PITCH"}   # PROC_TRAY_SHIM_PITCH: a layout spacing; CPANEL_Z0: a Z position (sub-plate + foot plate + rail); FP_SADDLE_RAIL_END: a Yd position (2 plates), not stock


def _is_inch_stock(v) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 or abs(v - round(v)) < 0.05:
        return False
    return abs(v / _SIXTEENTH - round(v / _SIXTEENTH)) < 0.012


_FRAC = r"(?:\d+-\d+/\d+|\d+/\d+|\d*[½¼¾⅛⅜⅝⅞]|\d+)"
_STOCK_NOUNIT = re.compile(rf"(?<![\w./])(?:{_FRAC}\s*[×x]\s*){{1,2}}(?:{_FRAC}|0?\.\d{{2,3}})(?=[^\w/.\d\-×x\"”]|$)")


def unitless_inch_stock(text: str) -> list[tuple[int, str]]:
    """(line, size) for each imperial stock size in a string literal written with no unit — `1×1×3/16` or
    `2×2×0.120` read as mm on a sheet that says ALL DIMS IN mm. A size counts as imperial when it carries a fraction
    or a decimal-inch wall; it must be followed by `in` or `"` (fmt_stock / fmt_tube / fmt_in do this)."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        for lit in re.finditer(r'f?"(?:[^"\\\n]|\\.)*"|f?\'(?:[^\'\\\n]|\\.)*\'', line):
            for m in _STOCK_NOUNIT.finditer(lit.group(0)):
                g = m.group(0)
                if not re.search(r"/|[½¼¾⅛⅜⅝⅞]|×\s*0?\.\d{2,3}$", g):
                    continue
                tail = lit.group(0)[m.end():m.end() + 6]
                if re.match(r'\s*(?:in\b|\\?"|mm|”|-in|[×x]\s*[\d{½¼¾⅛⅜⅝⅞])', tail):
                    continue
                out.append((i, g))
    return out


def inch_as_mm(text: str) -> list[tuple[int, str]]:
    """(line, finding) for each fmt_mm / fmt_dia / fmt_num call fed an inch-stock tbs_constants value (directly, via an
    `import … as`, or a plain local alias) on a line that doesn't also print that name inch-first."""
    sys.path.insert(0, _HERE)
    import tbs_constants as tc
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    lines = text.splitlines()

    def scope_alias(body_nodes, inherited: dict) -> dict:
        """name → tbs_constants name for one scope: its own imports + plain `X = CONST` / tuple aliases override the
        enclosing scope; any other assignment to a name drops it (a local that isn't the constant)."""
        al = dict(inherited)
        for n in body_nodes:
            if isinstance(n, ast.ImportFrom) and n.module == "tbs_constants":
                al.update({a.asname or a.name: a.name for a in n.names})
            elif isinstance(n, ast.Assign) and len(n.targets) == 1:
                t, v = n.targets[0], n.value
                pairs = (list(zip(t.elts, v.elts)) if isinstance(t, ast.Tuple) and isinstance(v, ast.Tuple)
                         else [(e, None) for e in t.elts] if isinstance(t, ast.Tuple) else [(t, v)])
                for tt, vv in pairs:
                    if isinstance(tt, ast.Name):
                        if isinstance(vv, ast.Name) and vv.id in al:
                            al[tt.id] = al[vv.id]
                        else:
                            al.pop(tt.id, None)
        return al

    def own_nodes(fn):
        """Every node in fn's body, not descending into nested defs."""
        stack, out = list(fn.body), []
        while stack:
            n = stack.pop()
            out.append(n)
            if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                stack.extend(ast.iter_child_nodes(n))
        return sorted(out, key=lambda n: (getattr(n, "lineno", 0), getattr(n, "col_offset", 0)))

    out = []

    def visit(nodes, al):
        for n in nodes:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit(own_nodes(n), scope_alias(own_nodes(n), al))
                continue
            if isinstance(n, ast.FormattedValue) and isinstance(n.value, ast.Name) and n.value.id in al:
                name, how = n.value.id, f"{{{n.value.id}}}"            # a raw f-string interpolation: prints 12.7, 3.175…
            elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("fmt_mm", "fmt_dia", "fmt_num")
                    and n.args and isinstance(n.args[0], ast.Name) and n.args[0].id in al):
                name, how = n.args[0].id, f"{n.func.id}({n.args[0].id})"
            else:
                continue
            const = al[name]
            if const in _NOT_STOCK or not _is_inch_stock(getattr(tc, const, None)):
                continue
            ln = lines[n.lineno - 1]
            if f"fmt_in({name}" in ln or f"fmt_stock({name}" in ln or "fmt_tube(" in ln or "fmt_shape(" in ln:
                continue
            out.append((n.lineno, f"{how} prints inch stock {getattr(tc, const):g}mm as mm — use fmt_stock / fmt_tube / fmt_in"))

    top = own_nodes(tree)
    visit(top, scope_alias(top, {}))
    return sorted(out)


def check(scripts: list[str]) -> tuple[list[str], list[str]]:
    dec, span = [], []
    for s in scripts:
        d, w = scan(s)
        dec += d
        span += w
    return dec, span


if __name__ == "__main__":
    if "--inch" in sys.argv:
        files = [a for a in sys.argv[1:] if a != "--inch"] or sorted(glob.glob(os.path.join(_HERE, "generate_*.py")))
        hits = [f"{os.path.relpath(f)}:{ln} {msg}" for f in files for ln, msg in inch_as_mm(open(f, encoding="utf-8").read())]
        print("\n".join(hits))
        print(f"{len(hits)} INCH label(s)")
        sys.exit(0)
    d, w = check(sys.argv[1:])
    for x in d:
        print("  ✗ " + x)
    for x in w:
        print("  ~ " + x)
    print(f"{len(d)} DECIMALS problem(s), {len(w)} SPAN warning(s)")
    sys.exit(1 if d else 0)
