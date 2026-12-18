#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
tidy_labels.py — the STATIC half of the label-tidy tool.

Scans a diagram generator for the SOURCE-detectable label anti-patterns codified in
skills/skill_label_placement.md and reports them; ``--fix`` auto-applies the safe,
unambiguous ones (preserving formatting via exact source-span splicing).

    python3 src/generators/tidy_labels.py --check    src/generators/generate_walkway_diagram.py
    python3 src/generators/tidy_labels.py --fix      src/generators/generate_walkway_diagram.py
    python3 src/generators/tidy_labels.py --check    src/generators/*.py      # sweep (static)
    python3 src/generators/tidy_labels.py --overflow src/generators/*.py      # render-based (needs matplotlib)
    python3 src/generators/tidy_labels.py --overflow --suggest <generator.py>  # + clear spots for flagged leaders
    python3 src/generators/tidy_labels.py --overflow --apply   <generator.py>  # + write them into the source

Auto-fixed (high confidence, scale-independent):
  * DIM range-suffix   — strip a redundant ``(X=a–b)`` / ``(Yd=…)`` / ``(Z=n)`` from a
                         draw_dim_* label; the extension lines already show the span (P7).
  * DIM unit-less      — a draw_dim_* label whose FIRST token is a measured value (a bare
                         number or a single ``{expr}``) but carries no unit → insert ``mm``
                         after it (P7).  Skips Ø-diameters, ``×`` specs, X=/Yd=/Z= station
                         labels, and named/text-leading dims — those conventionally omit mm.

Deliberately NOT auto-fixed / not flagged:
  * dimension label spacing — gone: draw_dim_* set the line→label gap in POINTS (tbs_drawing
    DIM_LABEL_GAP_PT), so there is no per-sheet ``offset`` left to tune.
  * multi-line leaders — on this project the 2D set is manufacturing blueprints where detailed
    callouts (part no., material, DN) are WANTED, so a line-count "spec-sheet" flag is noise.
  * text-on-FILL (a label with no bbox over hatched/dark geometry) — EVALUATED + REJECTED
    (2026-09-30): sparse hatch / light section fills read fine under text, so it flagged ~50 per
    generator. What IS checked (ON-GEOMETRY, below) is narrower: heavy solid outline INK through
    the core of the glyph box.

Reported only (need judgement or a rendered look — the /tidy-labels skill, P1/P8/P9):
  * LEADER range-suffix — a ``(X=…)`` on a leader may be a legit part id; a human/vision decides.
  * NOTES hand-wrapped  — a notes list with leading-space continuation items → use ``wrap=``.
  * DIM label-literal   — a dimension baked into a label string (``Ø900``) whose value == a
                          tbs_constants value → make it an f-expr so it can't go stale. This is the
                          string-embedded case lint.py's numeric-token scan can't see (complement).
  * ARCHAEOLOGY label   — a ``RETIRED`` / ``for reference`` / ``superseded`` / ``relocated`` /
                          ``(was …)`` callout on retired geometry → delete it and the ghost it names
                          (current design only; the drawing shows the as-built, history → changelog).
  * FS too small        — a ``fs`` / ``fontsize`` / ``title_fs`` literal below 4.0 (P9 legibility
                          floor) on a leader / draw_dim_* / draw_notes / ax.text call → enlarge it,
                          or open space so the label needn't shrink.
  * NOTES missing-comma — two adjacent string literals in a ``draw_notes([...])`` list (a MISSING
                          trailing comma) → Python concatenates the two items with no space (P8 r47).

The VISUAL rules (notes over geometry, leader in the nearest clear pocket, bbox on hatch,
title-block overlap) are NOT detectable from source — render + crop-zoom in the skill. But
the ONE mechanical visual failure — a label off the frame edge or overlapping another —
IS caught by the render-based ``--overflow`` pass:
  * ``--overflow``   — RENDER every sheet the generator's __main__ draws (via monkeypatched
                       Figure.savefig, no files written) and measure each text artist's bbox
                       against the FIGURE CANVAS edge — what actually clips in the PNG. A sheet
                       saved with bbox_inches="tight" can't clip (the canvas expands to the
                       artists), so its OVERFLOW scan is skipped entirely; only a sheet saved
                       WITHOUT tight can cut a label off the canvas. Reports OVERFLOW (off
                       LEFT/RIGHT/TOP/BOTTOM of the canvas by >``--tol``%, default 2) + CROWDED
                       (two DIFFERENT labels' TEXT boxes overlapping ≥60%% of the smaller — a
                       leader()/annotate label is measured WITHOUT its arrow, so a leader passing
                       near a label is not CROWDED; ``--no-collisions`` to skip; multi-line
                       whitespace still makes it advisory). ``--leader-cross`` adds LEADER-X: a
                       leader LINE running through the inner 60%% of another label's text.
  Sheet checks (every --overflow run; they see the layout AFTER the title block has sized itself to the
  sheet and the notes blocks have wrapped, so they report only what those could not fix):
  * ``OUTSIDE-FRAME``  — a label past the title block's left/right edge (a guard: the block spans the sheet).
  * ``ON-TITLE-BLOCK`` — a label drawn over the title block (a guard: the block drops below the content).
  * ``NOTES-OVERRUN``  — a notes line still wider than its box after wrapping (one unbreakable word).
  * ``NOTES-ON-GEOM``  — a notes box drawn over outline ink.
  * ``ON-GEOMETRY``    — heavy solid outline ink (lw ≥ OUTLINE_LW) through the core of a label
                         (a label with an opaque lbl_bg mask is exempt).
  * ``ARROW-X``        — a short dimension's outside arrow running through a label.
  * ``DENSE``          — text covers > DENSE_FRAC of one view: split the view (P12 density budget).
  ``--suggest`` searches a clear spot for every flagged LEADER label (inside the frame, clear of
  other labels / notes / outline ink, its leader crossing no label; least move + shortest leader)
  and prints the call's file:line with the new (x_txt, y_txt). ``--apply`` writes them into the
  source where unambiguous: one label per call line, a position the wrapper passed through
  unchanged, and an argument that is a number, ``expr ± number`` (the literal absorbs the shift)
  or a plain expression (``LX`` → ``LX + 22``). Everything else is printed and skipped.
  Needs matplotlib; the static ``--check``/``--fix`` path stays dependency-free (mpl imported lazily).
"""
import argparse
import ast
import glob
import io
import os
import re
import sys
import tokenize

# label = which positional arg carries the display string
LABEL_IDX = {"draw_dim_h": 4, "draw_dim_v": 4, "leader": 5}
UNIT_RE = re.compile(r"(mm|cm|°|deg|m²|mm²|²|kg)")
# a trailing " (X=…)" / " (Yd=…)" / " (Z=…)" coordinate range, just before the closing quote
RANGE_RE = re.compile(r"\s*\((?:X|Yd|Z)=[^)]*\)(?=[\"'])")
# a dim label we should NOT flag as unit-less — conventional diameter (Ø), a multi-dim/thread
# spec (×), or a coordinate/station reference (X= / Yd= / Z=). Those legitimately omit "mm".
NOUNIT_SKIP_RE = re.compile(r"Ø|×|\bX=|\bYd=|\bZ=|\bfmt_(?:dia|stock|in)\(")
# a label whose FIRST token is a measured value — a bare number (opt. ~ / decimals) or a single
# f-expr — captured so we can insert "mm" right after it: f?  quote  value  rest…quote
LEADING_VAL_RE = re.compile(r"""^(f?)(["'])(~?\d[\d.]*|\{[^{}]*\})(.*)\2$""", re.S)
# Gap B/E: a hardcoded DIMENSION baked into a label string (Ø900 / R450 / 800mm / 45°). lint's
# tokenizer flags bare numeric CODE literals but can't see a number inside a string literal — so a
# stale "Ø900" slips its net; this catches it here. Anchored to a dim sigil (Ø/R…/mm/°) to skip
# part-nos / grades. An f-expr ("{DRUM_D}mm") has no digit before the unit, so it never matches.
DIM_IN_LABEL_RE = re.compile(r"Ø\s*(\d+(?:\.\d+)?)|(?<![\w.])R(\d+(?:\.\d+)?)\b|(\d+(?:\.\d+)?)\s*(?:mm|cm|°)")
# Gap C/E: a drawn-archaeology callout string (retired/superseded/for-reference geometry label).
# House style is current-design-only, so "relocated/(was …)/(moved …)/formerly" are the same
# violation as RETIRED/superseded — the drawing shows the as-built, history goes in the changelog.
ARCH_RE = re.compile(r"RETIRED|SUPERSEDED|for reference|no longer|\(old\)|relocated|\(was\b|\(moved\b|formerly", re.I)

# P9 legibility floor: the minimum readable annotation font. A hand fit-shrink loop (drop fs to make
# a crowded label fit) can silently cross it; flag any fs/fontsize/title_fs LITERAL below this on a
# label-drawing call. Flag-only — a legitimate tidy may sit just above it, but nothing should go under.
FS_FLOOR = 4.0
FS_FUNCS = {"leader", "draw_dim_h", "draw_dim_v", "draw_notes", "text"}
FS_KWARGS = {"fs", "fontsize", "title_fs"}

_CONST_BY_VAL = None


def _notes_missing_comma(src):
    """P8 r47: a MISSING trailing comma between two strings in a draw_notes([...]) list makes Python
    implicitly concatenate them into one item — and if neither side carries a boundary space, the two
    run together with NO separating space (a silent render bug the AST can't see, since it collapses
    adjacent string literals). Tokenize-scan each draw_notes([...]) list; flag two adjacent STRING
    tokens at list depth ONLY when the join has no space (a deliberate long item split across lines
    keeps a trailing/leading space, so it's not flagged). Returns [(lineno, msg)]."""
    out = []
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except Exception:
        return out
    n = len(toks)
    i = 0
    while i < n:
        t = toks[i]
        if t.type == tokenize.NAME and t.string == "draw_notes":
            # find this call's argument list "[" (paren depth 1)
            depth_paren = 0
            j = i + 1
            list_start = None
            while j < n:
                tj = toks[j]
                if tj.type == tokenize.OP and tj.string == "(":
                    depth_paren += 1
                elif tj.type == tokenize.OP and tj.string == ")":
                    depth_paren -= 1
                    if depth_paren == 0:
                        break
                elif tj.type == tokenize.OP and tj.string == "[" and depth_paren == 1:
                    list_start = j
                    break
                j += 1
            if list_start is not None:
                depth_sq = 0
                prev_tok = None
                k = list_start
                while k < n:
                    tk = toks[k]
                    if tk.type == tokenize.OP and tk.string == "[":
                        depth_sq += 1
                    elif tk.type == tokenize.OP and tk.string == "]":
                        depth_sq -= 1
                        if depth_sq == 0:
                            break
                    elif depth_sq == 1:
                        if tk.type == tokenize.STRING:
                            if prev_tok is not None:
                                try:
                                    v1, v2 = ast.literal_eval(prev_tok.string), ast.literal_eval(tk.string)
                                except Exception:
                                    v1 = v2 = " "      # can't eval → assume intentional, don't flag
                                if v1 and v2 and not v1.endswith((" ", "\n", "\t")) \
                                        and not v2.startswith((" ", "\n", "\t")):
                                    out.append((tk.start[0], "adjacent string literals concatenate with NO "
                                                "separating space — likely a missing trailing comma (P8 r47)"))
                            prev_tok = tk
                        elif tk.type in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT,
                                         tokenize.INDENT, tokenize.DEDENT):
                            pass                       # whitespace/comment between items — ignore
                        else:
                            prev_tok = None            # a comma / + / expr / name resets the run
                    k += 1
            i = j
        i += 1
    return out


def _const_by_val():
    """value → constant NAME, for DISTINCTIVE constants only — uniquely-owned, |v| >= 50, and NOT a
    round multiple of 10. This is lint.py's precision filter: coincidental matches cluster on round
    values (50, 300, 600) and shared values, while a genuine should-be-a-constant dimension is oddly
    specific (76, 89, 114). Without it a label "50mm" false-matches a dozen 50-valued coords. Matched
    against numbers embedded in LABEL STRINGS, which lint's numeric-token scan can't see. Guarded +
    cached so the static --check stays robust where tbs_constants can't import."""
    global _CONST_BY_VAL
    if _CONST_BY_VAL is None:
        _CONST_BY_VAL = {}
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import tbs_constants as K
            by_val = {}
            for n in dir(K):
                if n.startswith("_") or not n.isupper():
                    continue
                v = getattr(K, n)
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    continue
                by_val.setdefault(round(float(v), 5), []).append(n)
            _CONST_BY_VAL = {v: names[0] for v, names in by_val.items()
                             if len(names) == 1 and abs(v) >= 50 and v % 10 != 0}
        except Exception:
            _CONST_BY_VAL = {}
    return _CONST_BY_VAL


class Finding:
    # Fixes are applied by exact source-SEGMENT replacement (old → new) on the finding's line —
    # NOT char/byte spans, because ast col_offset is byte-based and the source is full of
    # non-ASCII (– × ° Ø), which desyncs any char-offset splice.
    def __init__(self, rule, line, msg, fixable=False, old=None, new=None):
        self.rule, self.line, self.msg = rule, line, msg
        self.fixable, self.old, self.new = fixable, old, new


def _fname(call):
    f = call.func
    return f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")


def analyze(src, path):
    tree = ast.parse(src)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = _fname(node)
        if fn not in LABEL_IDX:
            continue
        idx = LABEL_IDX[fn]
        label = node.args[idx] if len(node.args) > idx else None
        is_dim = fn.startswith("draw_dim")
        if not isinstance(label, (ast.Constant, ast.JoinedStr)):
            continue
        seg = ast.get_source_segment(src, label)
        if seg is None or "\n" in seg:   # only single-line label segments are auto-fixable
            continue

        # ── coordinate-range suffix ────────────────────────────────────────────
        m = RANGE_RE.search(seg)
        if m:
            if is_dim:
                out.append(Finding("DIM range-suffix", label.lineno,
                                   f"strip {m.group().strip()!r} (span shown by extension lines)",
                                   True, seg, RANGE_RE.sub("", seg)))
            else:
                out.append(Finding("LEADER range-suffix", label.lineno,
                                   f"has {m.group().strip()!r} — keep only if it's a real part id (else strip)"))

        # ── unit-less dimension ────────────────────────────────────────────────
        # Only a dim whose FIRST token is a measured value gets mm; skip Ø / × / station
        # labels (conventional) and named/text-leading dims (deck Z140, "WALL" — intentional).
        if is_dim and not UNIT_RE.search(seg) and not NOUNIT_SKIP_RE.search(seg):
            m = LEADING_VAL_RE.match(seg)
            if m:
                fpref, q, val, rest = m.groups()
                new = f"{fpref}{q}{val}mm{rest}{q}"     # insert mm right after the leading value
                out.append(Finding("DIM unit-less", label.lineno,
                                   f"add 'mm' after leading value ({val})", True, seg, new))
            # non-numeric-leading dims are named/station labels — deliberately not flagged.

        # ── hardcoded dimension in the label TEXT that equals a constant (Gap B) ─
        cbv = _const_by_val()
        if cbv:
            for dm in DIM_IN_LABEL_RE.finditer(seg):
                tok = next(g for g in dm.groups() if g)
                nm = cbv.get(round(float(tok), 5))
                if nm and nm not in seg:
                    out.append(Finding("DIM label-literal", label.lineno,
                                       f"label hardcodes {dm.group().strip()!r} (== tbs_constants.{nm}) "
                                       f"— use an f-expr so it can't go stale"))

    # NOTE: no LEADER "spec-sheet" (≥3-line) rule. On this project the 2D set is a set of
    # manufacturing blueprints where completeness is the point, so detailed multi-line callouts
    # (bearing part no., plate spec, valve DN) are usually WANTED. Whether a secondary line is
    # genuinely redundant vs buildable detail is a judgement — the visual /tidy-labels pass, not a
    # blanket line-count flag (it fired ~30× here, almost all legitimate).

    # ── hand-wrapped notes lists (draw_notes(..., [ ... ], ...)) ────────────────
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _fname(node) == "draw_notes":
            for a in node.args:
                if isinstance(a, ast.List):
                    cont = [e for e in a.elts
                            if isinstance(e, ast.Constant) and isinstance(e.value, str)
                            and e.value[:3] == "   "]
                    if cont:
                        out.append(Finding("NOTES hand-wrapped", a.lineno,
                                           f"{len(cont)} hand-wrapped continuation line(s) → pass logical "
                                           f"one-string notes + wrap= (P8)"))

    # ── drawn-archaeology labels (Gap C) — a "RETIRED"/"for reference"/"superseded" callout on
    # retired geometry. House style is current-design-only (history → changelog), so the label AND
    # the ghost it names should go. Short strings only, to skip a docstring/note that uses the word.
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) <= 60:
            am = ARCH_RE.search(node.value)
            if am:
                out.append(Finding("ARCHAEOLOGY label", node.lineno,
                                   f"{am.group()!r} in {node.value.strip()[:40]!r} — remove the retired "
                                   f"geometry + its label (current design only)"))

    # ── legibility floor (P9) — a label fs literal below FS_FLOOR is too small to read ──
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _fname(node) in FS_FUNCS:
            for kw in node.keywords:
                if kw.arg in FS_KWARGS and isinstance(kw.value, ast.Constant) \
                        and isinstance(kw.value.value, (int, float)) \
                        and not isinstance(kw.value.value, bool) and kw.value.value < FS_FLOOR:
                    out.append(Finding("FS too small", kw.value.lineno,
                                       f"{kw.arg}={kw.value.value} is below the {FS_FLOOR} legibility "
                                       f"floor (P9) — enlarge, or open space so it needn't shrink"))

    # ── missing trailing comma between draw_notes list items (P8 r47) ────────────
    for lineno, msg in _notes_missing_comma(src):
        out.append(Finding("NOTES missing-comma", lineno, msg))
    return out


def apply_fixes(src, findings):
    """Replace each fixed label's exact source segment on its own line (offset-free)."""
    lines = src.split("\n")
    n = 0
    for f in findings:
        if not f.fixable:
            continue
        i = f.line - 1
        if f.old in lines[i]:
            lines[i] = lines[i].replace(f.old, f.new, 1)
            n += 1
    return "\n".join(lines), n


# ─────────────────────────────────────────────────────────────────────────────
# RENDER-BASED overflow/collision pass (--overflow). The STATIC checks above can't
# see where a label lands; this one RENDERS each sheet the generator draws and
# measures every text artist's bbox against the FIGURE CANVAS edge — the real clip
# boundary of the saved PNG. A sheet saved with bbox_inches="tight" cannot clip (its
# canvas grows to fit the artists), so its overflow scan is skipped; only a non-tight
# save can cut a label off the canvas. Catches the one visual failure mode that IS
# mechanical: a leader/dim/notes label actually cut off (P8/P1) or overlapping another.
# Heavy deps (matplotlib) are imported lazily so the static path stays dep-free.
# ─────────────────────────────────────────────────────────────────────────────
def _clip_label(s):
    s = " / ".join(p.strip() for p in s.splitlines() if p.strip())
    return (s[:44] + "…") if len(s) > 45 else s


def _savefig_is_tight(kwargs):
    """True when this savefig crops to the artists (``bbox_inches="tight"``) — then NOTHING clips:
    the saved canvas expands to include every label, so a label past an axis box is just margin."""
    import matplotlib
    bbox = kwargs.get("bbox_inches", matplotlib.rcParams.get("savefig.bbox"))
    return bbox == "tight"


def _scan_figure_clip(fig, renderer, sheet, findings, tol_frac):
    """Record every Text artist whose rendered bbox is cut off by the FIGURE CANVAS edge.

    This is what actually clips a label in the saved PNG: saving WITHOUT bbox_inches="tight"
    rasterizes only the figure canvas (0..W, 0..H in display px), so any text poking past the
    canvas loses those pixels. Measured against the canvas edge, NOT the axes data-box — a
    label sitting in the margin outside an axis("off") box reads fine as long as it stays on
    the canvas (the old axes-box measure over-reported every such deliberate margin caption)."""
    import matplotlib.text as mtext
    fb = fig.bbox
    fw, fh = fb.width, fb.height
    if fw <= 0 or fh <= 0:
        return
    tol_x, tol_y = tol_frac * fw, tol_frac * fh
    for t in fig.findobj(mtext.Text):
        if not t.get_visible():
            continue
        s = t.get_text()
        if not s or not s.strip():
            continue                                   # empty (e.g. the arrow-only annotate of a dim)
        try:
            bb = t.get_window_extent(renderer)
        except Exception:
            continue
        if bb.width <= 0 or bb.height <= 0:
            continue
        sides = []
        if -bb.x0 > tol_x:
            sides.append(("off LEFT", (-bb.x0) / fw))
        if bb.x1 - fw > tol_x:
            sides.append(("off RIGHT", (bb.x1 - fw) / fw))
        if -bb.y0 > tol_y:
            sides.append(("off BOTTOM", (-bb.y0) / fh))
        if bb.y1 - fh > tol_y:
            sides.append(("off TOP", (bb.y1 - fh) / fh))
        if sides:
            desc = ", ".join(f"{d} +{f * 100:.0f}%" for d, f in sides)
            findings.append((sheet, "OVERFLOW", _clip_label(s), desc))


def _text_only_extent(t, renderer):
    """Display bbox of the label TEXT alone. An Annotation's own get_window_extent unions the
    arrow patch, so a leader's box spans tip-to-label and swallows every label the line merely
    passes near; Text.get_window_extent is the glyph box only (the annotate's text position is
    already resolved by the canvas draw)."""
    import matplotlib.text as mtext
    return mtext.Text.get_window_extent(t, renderer)


def _segment_hits_box(p0, p1, box):
    """Liang–Barsky: does segment p0→p1 pass through the axis-aligned box (x0, x1, y0, y1)?"""
    x0, x1, y0, y1 = box
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
        if p == 0:
            if q < 0:
                return False
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return False
    return True


def _scan_axes_collisions(ax, renderer, sheet, findings, leader_cross=False):
    """Record pairs of DIFFERENT Text labels in `ax` whose rendered TEXT boxes substantially overlap.

    Text-only boxes (``_text_only_extent``): a leader line is not label ink for CROWDED. With
    ``leader_cross`` also record a leader LINE that runs through the core of another label's text."""
    import matplotlib.text as mtext
    boxes, leaders, arts = [], [], []
    for t in ax.get_children():
        if not isinstance(t, mtext.Text) or not t.get_visible():
            continue
        s = t.get_text()
        if not s or not s.strip():
            continue
        try:
            bb = _text_only_extent(t, renderer)
        except Exception:
            continue
        if bb.width <= 0 or bb.height <= 0:
            continue
        boxes.append((_clip_label(s), bb.x0, bb.x1, bb.y0, bb.y1))
        arts.append(t)
        arrow = getattr(t, "arrow_patch", None)
        if leader_cross and arrow is not None and arrow.get_visible():
            try:
                # polylines per sub-path: the raw vertex list carries MOVETO jumps and a CLOSEPOLY (0, 0)
                polys = arrow.get_transform().transform_path(arrow.get_path()).to_polygons(closed_only=False)
            except Exception:
                continue
            leaders.append((len(boxes) - 1, polys))
    for i in range(len(boxes)):
        si, ix0, ix1, iy0, iy1 = boxes[i]
        ai = (ix1 - ix0) * (iy1 - iy0)
        for j in range(i + 1, len(boxes)):
            sj, jx0, jx1, jy0, jy1 = boxes[j]
            ox = min(ix1, jx1) - max(ix0, jx0)
            oy = min(iy1, jy1) - max(iy0, jy0)
            if ox <= 0 or oy <= 0:
                continue
            aj = (jx1 - jx0) * (jy1 - jy0)
            frac = (ox * oy) / max(1e-9, min(ai, aj))
            if frac >= 0.6 and si != sj:               # substantial overlap of two DIFFERENT labels
                mover = arts[i] if hasattr(arts[i], "xyann") else arts[j]
                findings.append((sheet, "CROWDED", si, f"overlaps “{sj}” ({frac * 100:.0f}%)", mover))
    for i, polys in leaders:
        si = boxes[i][0]
        for j, (sj, x0, x1, y0, y1) in enumerate(boxes):
            if j == i or sj == si:
                continue
            # inner 60% of the glyph box: a line grazing a label's edge/padding stays readable
            mx, my = 0.2 * (x1 - x0), 0.2 * (y1 - y0)
            core = (x0 + mx, x1 - mx, y0 + my, y1 - my)
            if any(_segment_hits_box(v[k], v[k + 1], core) for v in polys for k in range(len(v) - 1)):
                findings.append((sheet, "LEADER-X", si, f"leader crosses “{sj}”", arts[i]))


# ── Sheet-frame / geometry checks (render-based) ─────────────────────────────────────────────────────────────────
# A label is SIZED in points but PLACED in mm, so what a reader sees as "a label in the wrong place" only exists on the
# rendered page. These run after the canvas draw — i.e. after the title block has sized itself and the notes blocks'
# draw-time wrap — so they report what is left once the helpers have done what they can.
OUTLINE_LW = 1.0        # a solid line/edge at least this heavy is drawing ink a label must not sit on
DENSE_FRAC = 0.22       # text ink above this share of a view's area → split the view (skill_label_placement P12)


def _is_tb(a):
    return getattr(a, "_tbs_title_block", False)


def _is_notes(a):
    return type(a).__name__ == "_NotesBlock"


def _title_block_box(fig, renderer):
    """Display bbox of each title block's border on the sheet (the tagged white box)."""
    import matplotlib.patches as mpatches
    out = []
    for ax in fig.axes:
        for a in ax.patches:
            if _is_tb(a) and isinstance(a, mpatches.FancyBboxPatch) and a.get_facecolor()[3] > 0:
                out.append(a.get_window_extent(renderer))
                break
    return out


def _labels(ax, renderer):
    """(text artist, display bbox) for every visible, non-empty label in `ax`, notes-block lines included, title
    block excluded."""
    import matplotlib.text as mtext
    out = []

    def add(t):
        if not isinstance(t, mtext.Text) or _is_tb(t) or not t.get_visible() or not t.get_text().strip():
            return
        try:
            bb = mtext.Text.get_window_extent(t, renderer)
        except Exception:
            return
        if bb.width > 0 and bb.height > 0:
            out.append((t, bb))

    for a in ax.get_children():
        if _is_notes(a):
            for c in a.get_children():
                add(c)
        else:
            add(a)
    return out


def _ink_paths(ax, renderer):
    """Display-space (path, bbox, artist) for the heavy solid outline ink in `ax`: Line2D / patch edges with
    lw ≥ OUTLINE_LW and a solid style. Dimension arrows, leaders, center/hidden lines and the title block are not
    outline ink."""
    import matplotlib.lines as mlines
    import matplotlib.patches as mpatches
    out = []
    for a in list(ax.lines) + list(ax.patches):
        if _is_tb(a) or not a.get_visible() or a is ax.patch:
            continue
        if a.get_linewidth() < OUTLINE_LW or a.get_linestyle() not in ("-", "solid"):
            continue
        if isinstance(a, mpatches.Patch) and a.get_edgecolor()[3] == 0:
            continue
        if isinstance(a, mlines.Line2D) and a.get_linestyle() in ("None", "none", ""):
            continue
        try:
            if isinstance(a, mlines.Line2D):
                path = a.get_transform().transform_path(a.get_path())
            else:
                path = a.get_transform().transform_path(a.get_path())
            bb = path.get_extents()
        except Exception:
            continue
        clip = a.get_clip_box() if a.get_clip_on() else None
        out.append((path, bb, clip))
    return out


def _core(bb, frac=0.15):
    from matplotlib.transforms import Bbox
    mx, my = frac * bb.width, frac * bb.height
    return Bbox.from_extents(bb.x0 + mx, bb.y0 + my, bb.x1 - mx, bb.y1 - my)


def _ink_hits(paths, box):
    for path, pb, clip in paths:
        if pb.x1 < box.x0 or pb.x0 > box.x1 or pb.y1 < box.y0 or pb.y0 > box.y1:
            continue
        if clip is not None and (clip.x1 < box.x0 or clip.x0 > box.x1 or clip.y1 < box.y0 or clip.y0 > box.y1):
            continue
        if path.intersects_bbox(box, filled=False):
            return True
    return False


def _boxes_hit(a, b, pad=0.0):
    return not (a.x1 + pad <= b.x0 or b.x1 + pad <= a.x0 or a.y1 + pad <= b.y0 or b.y1 + pad <= a.y0)


def _scan_sheet(fig, renderer, sheet, findings):
    """OUTSIDE-FRAME, ON-TITLE-BLOCK, NOTES-OVERRUN, NOTES-ON-GEOMETRY, LABEL-ON-GEOMETRY, ARROW-X, DENSE."""
    import matplotlib.text as mtext
    tbs = _title_block_box(fig, renderer)
    pt = fig.dpi / 72.0
    for ax in fig.axes:
        labels = _labels(ax, renderer)
        ink = _ink_paths(ax, renderer)
        # frame: inside the title block's horizontal span, clear of the title block itself
        for t, bb in labels:
            for tb in tbs:
                if bb.x0 < tb.x0 - 2 * pt or bb.x1 > tb.x1 + 2 * pt:
                    side = "LEFT" if bb.x0 < tb.x0 - 2 * pt else "RIGHT"
                    by = (tb.x0 - bb.x0) if side == "LEFT" else (bb.x1 - tb.x1)
                    findings.append((sheet, "OUTSIDE-FRAME", _clip_label(t.get_text()),
                                     f"past the title block {side} by {by / pt:.0f}pt", t))
                elif _boxes_hit(bb, tb) and bb.y1 > tb.y0:
                    findings.append((sheet, "ON-TITLE-BLOCK", _clip_label(t.get_text()), "label over the title block", t))
        # notes blocks: wrapped text still wider than the box (one long word), box drawn over geometry
        for a in ax.get_children():
            if not _is_notes(a):
                continue
            for line in a.overrun:
                findings.append((sheet, "NOTES-OVERRUN", _clip_label(line), "wider than its box (unbreakable word)", None))
            if a._rect is not None:
                rb = a._rect.get_window_extent(renderer)
                inner = _core(rb, 0.0)
                if _ink_hits(ink, inner):
                    first = a.notes[0] if a.notes else ""
                    findings.append((sheet, "NOTES-ON-GEOM", _clip_label(first), "notes box drawn over outline ink", None))
        # labels on outline ink (the core of the glyph box, so a line grazing the padding is not counted)
        notes_texts = {id(c) for a in ax.get_children() if _is_notes(a) for c in a.get_children()}
        for t, bb in labels:
            if id(t) in notes_texts:
                continue
            if t.get_bbox_patch() is not None and t.get_bbox_patch().get_facecolor()[3] > 0.9:
                continue                                           # masked label (lbl_bg) — reads fine on ink
            if _ink_hits(ink, _core(bb)):
                findings.append((sheet, "ON-GEOMETRY", _clip_label(t.get_text()), "text crosses outline ink", t))
        # outside dimension arrows (short spans) running through a label
        for a in ax.get_children():
            if type(a).__name__ != "_DimArrows":
                continue
            pats = a._patches()
            if len(pats) < 3:
                continue
            for pa in pats[:2]:
                pa.set_figure(fig); pa.axes = ax; pa.set_transform(ax.transData)
                try:
                    pb = pa.get_window_extent(renderer)
                except Exception:
                    continue
                for t, bb in labels:
                    if _boxes_hit(_core(bb), pb):
                        findings.append((sheet, "ARROW-X", _clip_label(t.get_text()), "an outside dim arrow runs through it", t))
        # density: text ink share of the view
        abox = ax.get_window_extent(renderer)
        area = abox.width * abox.height
        if area > 0 and len(labels) >= 12:
            frac = sum(bb.width * bb.height for _, bb in labels) / area
            if frac > DENSE_FRAC:
                findings.append((sheet, "DENSE", f"{len(labels)} labels",
                                 f"text covers {frac * 100:.0f}% of the view — split it (P12)", None))


# ── --suggest / --apply: search a clear spot for a flagged leader label ──────────────────────────────────────────
SUGGEST_R_PT = 160      # search radius around the label's current spot
SUGGEST_PAD_PT = 3      # clearance kept from other labels / ink / frame


def _suggest_for(t, fig, ax, renderer, tbs):
    """A clear display shift (dx, dy) px for leader label `t`, or None. Candidates on a ring grid around the current
    spot; each must sit inside the frame (above the title block), clear other labels, the notes boxes and outline
    ink, and its leader must not cross another label. Lowest (shift + ⅓ leader length) wins."""
    import math
    import matplotlib.text as mtext
    pt = fig.dpi / 72.0
    pad = SUGGEST_PAD_PT * pt
    bb = mtext.Text.get_window_extent(t, renderer)
    others = [b for o, b in _labels(ax, renderer) if o is not t]
    for a in ax.get_children():
        if _is_notes(a) and a._rect is not None:
            others.append(a._rect.get_window_extent(renderer))
    others += tbs
    ink = _ink_paths(ax, renderer)
    abox = ax.get_window_extent(renderer)
    if tbs:                                   # the frame is the title block's span, not the axes box
        from matplotlib.transforms import Bbox
        abox = Bbox.from_extents(min(t.x0 for t in tbs), abox.y0, max(t.x1 for t in tbs), abox.y1)
    band = max([tb.y1 for tb in tbs], default=abox.y0)
    tip = ax.transData.transform(t.xy)
    step = max(bb.height * 0.6, 4 * pt)
    best = None
    n = int(SUGGEST_R_PT * pt / step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            dx, dy = i * step, j * step
            d = math.hypot(dx, dy)
            if d == 0 or d > SUGGEST_R_PT * pt:
                continue
            from matplotlib.transforms import Bbox
            nb = Bbox.from_extents(bb.x0 + dx, bb.y0 + dy, bb.x1 + dx, bb.y1 + dy)
            if nb.x0 < abox.x0 + pad or nb.x1 > abox.x1 - pad or nb.y1 > abox.y1 - pad or nb.y0 < band + pad:
                continue
            if any(_boxes_hit(nb, o, pad) for o in others):
                continue
            grown = Bbox.from_extents(nb.x0 - pad / 2, nb.y0 - pad / 2, nb.x1 + pad / 2, nb.y1 + pad / 2)
            if _ink_hits(ink, grown):
                continue
            c = ((nb.x0 + nb.x1) / 2, (nb.y0 + nb.y1) / 2)
            if any(_seg_hits(tip, c, _core(o)) for o in others):
                continue
            score = d + math.hypot(c[0] - tip[0], c[1] - tip[1]) / 3
            if best is None or score < best[0]:
                best = (score, dx, dy)
    return None if best is None else best[1:]


def _seg_hits(p0, p1, box):
    return _segment_hits_box(p0, p1, (box.x0, box.x1, box.y0, box.y1))


def _suggestions(fig, renderer, sheet, findings, out):
    """For each flagged leader label in this figure, append (src, old_xy, new_xy, text) to `out`."""
    tbs = _title_block_box(fig, renderer)
    seen = set()
    for f in findings:
        if f[0] != sheet or len(f) < 5 or f[4] is None:
            continue
        t = f[4]
        if id(t) in seen or not hasattr(t, "xyann") or getattr(t, "_tbs_src", None) is None:
            continue
        seen.add(id(t))
        ax = t.axes
        mv = _suggest_for(t, fig, ax, renderer, tbs)
        if mv is None:
            out.append((t._tbs_src, tuple(t.xyann), None, _clip_label(t.get_text()), f[1]))
            continue
        a = ax.transData.transform(t.xyann)
        nx, ny = ax.transData.inverted().transform((a[0] + mv[0], a[1] + mv[1]))
        out.append((t._tbs_src, tuple(t.xyann), (round(nx), round(ny)), _clip_label(t.get_text()), f[1]))


def _apply_suggestions(sugs):
    """Rewrite each suggested leader call's x_txt / y_txt in place where that is unambiguous: the call line yields one
    label, the position reached leader() unchanged, and each argument is a number or `expr ± number` (the literal
    absorbs the shift). Returns (applied, skipped-with-reason)."""
    import ast
    import inspect
    by_file, applied, skipped = {}, 0, []
    counts = {}
    for src, old, new, text, kind in sugs:
        if src:
            counts[(src["file"], src["line"])] = counts.get((src["file"], src["line"]), 0) + 1
    for src, old, new, text, kind in sugs:
        if new is None or not src:
            continue
        key = (src["file"], src["line"])
        if counts[key] > 1:
            skipped.append((text, "call line draws several labels (loop/helper)"))
            continue
        if not src["identity"]:
            skipped.append((text, f"{src['callee']}() transforms the position — edit by hand"))
            continue
        by_file.setdefault(src["file"], []).append((src, old, new, text))
    for path, items in by_file.items():
        raw = open(path, "rb").read()
        tree = ast.parse(raw)
        lines = raw.split(b"\n")
        starts = [0]
        for ln in lines:
            starts.append(starts[-1] + len(ln) + 1)
        edits = []
        for src, old, new, text in items:
            calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and n.lineno <= src["line"] <= n.end_lineno
                     and (getattr(n.func, "id", None) or getattr(n.func, "attr", None)) == src["callee"]]
            if len(calls) != 1:
                skipped.append((text, "call not found uniquely in source"))
                continue
            call = calls[0]
            names = _param_names(src, path)
            if names is None:
                skipped.append((text, "callee signature unknown"))
                continue
            args, slot = {}, 0
            for a in call.args:
                if isinstance(a, ast.Starred):
                    if slot != 1:                  # only the `*tip` idiom (x_tip, y_tip from one call) maps safely
                        args = None
                        break
                    slot += 2
                    continue
                if slot < len(names):
                    args[names[slot]] = a
                slot += 1
            if args is None:
                skipped.append((text, "starred arguments — edit by hand"))
                continue
            for k in call.keywords:
                args[k.arg] = k.value
            ok = True
            pend = []
            for nm, o, n in (("x_txt", old[0], new[0]), ("y_txt", old[1], new[1])):
                node = args.get(nm)
                delta = n - o
                if abs(delta) < 0.5:
                    continue
                rep = _shift_literal(node, delta, raw, starts)
                if rep is None:
                    ok = False
                    break
                pend.append(rep)
            if not ok:
                skipped.append((text, "position is not a plain expression — edit by hand"))
                continue
            edits += pend
            applied += 1
        for a, b, txt in sorted(edits, reverse=True):
            raw = raw[:a] + txt.encode() + raw[b:]
        ast.parse(raw)
        open(path, "wb").write(raw)
    return applied, skipped


def _param_names(src, path):
    """Positional parameter names of the called function (leader or a generator-local wrapper)."""
    import ast
    if src["callee"] == "leader":
        return ["ax", "x_tip", "y_tip", "x_txt", "y_txt", "label"]
    tree = ast.parse(open(path, "rb").read())
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == src["callee"]:
            return [a.arg for a in n.args.posonlyargs + n.args.args]
    return None


def _shift_literal(node, delta, raw, starts):
    """(start, end, new_text) that moves `node`'s value by delta: a number → the new number; `expr + n` / `expr - n`
    → n adjusted; any other name / call / expression → `expr ± delta`. None for anything else (a conditional, …)."""
    import ast
    pos = lambda l, c: starts[l - 1] + c
    def num(v):
        r = round(v)
        return str(int(r)) if abs(v - r) < 1e-6 else f"{v:.1f}"
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return (pos(node.lineno, node.col_offset), pos(node.end_lineno, node.end_col_offset), num(node.value + delta))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant):
        return (pos(node.lineno, node.col_offset), pos(node.end_lineno, node.end_col_offset), num(-node.operand.value + delta))
    if isinstance(node, ast.BinOp) and isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float)):
        r = node.right
        if isinstance(node.op, ast.Add):
            v = r.value + delta
        elif isinstance(node.op, ast.Sub):
            v = r.value - delta
        else:
            return None
        if v < 0:              # keep the operator: x + -5 reads badly; flip it
            op_txt = " - " if isinstance(node.op, ast.Add) else " + "
            return (pos(node.left.end_lineno, node.left.end_col_offset), pos(r.end_lineno, r.end_col_offset),
                    op_txt + num(-v))
        return (pos(r.lineno, r.col_offset), pos(r.end_lineno, r.end_col_offset), num(v))
    if isinstance(node, (ast.Name, ast.Attribute, ast.Call, ast.Subscript, ast.BinOp)):
        a, b = pos(node.lineno, node.col_offset), pos(node.end_lineno, node.end_col_offset)
        body = raw[a:b].decode()
        if isinstance(node, ast.BinOp):
            body = f"({body})"
        r = round(delta)
        return (a, b, f"{body} {'+' if r >= 0 else '-'} {abs(r)}")
    return None


def overflow_pass(path, tol_frac=0.02, collide=True, leader_cross=False, suggest=None):  # tol_frac: fraction of the FIGURE canvas
    """Render every sheet `path`'s main() draws and return (sheet, kind, text, detail[, artist]) findings. With a
    `suggest` list, append a clear-spot suggestion for every flagged leader label to it."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.figure import Figure

    findings = []
    orig_savefig = Figure.savefig

    def patched_savefig(self, fname, *a, **k):
        sheet = os.path.basename(fname) if isinstance(fname, (str, bytes, os.PathLike)) else "<figure>"
        try:
            self.canvas.draw()
            renderer = self.canvas.get_renderer()
            if not _savefig_is_tight(k):               # tight bbox expands to include every label → nothing clips
                _scan_figure_clip(self, renderer, str(sheet), findings, tol_frac)
            if collide:
                for ax in self.axes:
                    _scan_axes_collisions(ax, renderer, str(sheet), findings, leader_cross=leader_cross)
                _scan_sheet(self, renderer, str(sheet), findings)
            if suggest is not None:
                _suggestions(self, renderer, str(sheet), findings, suggest)
        except Exception as ex:                        # never let the check crash the render sweep
            findings.append((str(sheet), "ERROR", "", f"scan failed: {ex}"))
        return                                          # skip the real write — read-only check

    import contextlib
    import runpy
    d = os.path.dirname(os.path.abspath(path))
    added = d not in sys.path
    if added:
        sys.path.insert(0, d)                           # sibling imports (tbs_drawing, …)
    saved_argv = sys.argv[:]
    sys.argv = [path]                                   # a generator's __main__ may read sys.argv
    Figure.savefig = patched_savefig
    try:
        # run the file AS __main__ so it renders however it's wired (main() or a module-level block)
        with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
            runpy.run_path(path, run_name="__main__")
    except Exception as ex:
        findings.append(("<module>", "ERROR", "", f"render failed: {ex}"))
    finally:
        Figure.savefig = orig_savefig
        sys.argv = saved_argv
        if added and d in sys.path:
            sys.path.remove(d)
        plt.close("all")
    return findings


ORDER = {"OVERFLOW": 0, "OUTSIDE-FRAME": 1, "ON-TITLE-BLOCK": 2, "NOTES-OVERRUN": 3, "NOTES-ON-GEOM": 4,
         "CROWDED": 5, "ON-GEOMETRY": 6, "ARROW-X": 7, "LEADER-X": 8, "DENSE": 9, "ERROR": 10}
COLOR = {"OVERFLOW": "\033[31m", "OUTSIDE-FRAME": "\033[31m", "ON-TITLE-BLOCK": "\033[31m", "NOTES-OVERRUN": "\033[31m",
         "NOTES-ON-GEOM": "\033[33m", "CROWDED": "\033[33m", "ON-GEOMETRY": "\033[33m", "ARROW-X": "\033[33m",
         "LEADER-X": "\033[36m", "DENSE": "\033[36m", "ERROR": "\033[35m"}


def run_overflow(files, tol_frac, collide, leader_cross=False, suggest=False, apply=False):
    total = 0
    for path in sorted(set(files)):
        rel = path.replace("src/generators/", "")
        sugs = [] if (suggest or apply) else None
        try:
            findings = overflow_pass(path, tol_frac=tol_frac, collide=collide, leader_cross=leader_cross,
                                     suggest=sugs)
        except SyntaxError as ex:
            print(f"  {rel}: SKIP (syntax: {ex})")
            continue
        if not findings:
            continue
        findings.sort(key=lambda f: (f[0], ORDER.get(f[1], 99)))
        print(f"\n\033[1m{rel}\033[0m")
        cur = None
        for f in findings:
            sheet, kind, text, detail = f[:4]
            if sheet != cur:
                print(f"  \033[1m{sheet}\033[0m")
                cur = sheet
            label = f"“{text}” " if text else ""
            print(f"    {COLOR.get(kind, '')}{kind:<14}\033[0m {label}— {detail}")
            total += (kind != "ERROR")
        if sugs:
            print("  \033[1msuggested leader-text positions\033[0m (x_txt, y_txt)")
            for src, old, new, text, kind in sugs:
                at = f"{os.path.basename(src['file'])}:{src['line']}" if src else "?"
                if new is None:
                    print(f"    {at:<34} “{text}” — no clear spot within {SUGGEST_R_PT}pt; move it by hand or split the view")
                else:
                    print(f"    {at:<34} “{text}” ({old[0]:.0f}, {old[1]:.0f}) → ({new[0]}, {new[1]})  [{kind}]")
        if apply and sugs:
            n, skipped = _apply_suggestions(sugs)
            print(f"  \033[32m→ applied {n} move(s)\033[0m")
            for text, why in skipped:
                print(f"    skipped “{text}” — {why}")
    print(f"\n{total} finding(s) — fix per skill_label_placement.md; --suggest prints clear spots for leader labels.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Static label-tidy: report/auto-fix source-detectable label issues.")
    ap.add_argument("paths", nargs="+", help="generator .py file(s) or globs")
    ap.add_argument("--check", action="store_true", help="report only (default)")
    ap.add_argument("--fix", action="store_true", help="auto-apply the safe fixes in place")
    ap.add_argument("--overflow", action="store_true",
                    help="RENDER each sheet and report labels off the frame edge / overlapping (render-based, needs matplotlib)")
    ap.add_argument("--no-collisions", action="store_true", help="with --overflow: report frame-overflow only, skip label collisions")
    ap.add_argument("--leader-cross", action="store_true",
                    help="with --overflow: also report a leader LINE running through another label's text (advisory)")
    ap.add_argument("--suggest", action="store_true",
                    help="with --overflow: for each flagged leader label, search a clear spot and print the new x_txt, y_txt")
    ap.add_argument("--apply", action="store_true",
                    help="with --overflow: write the suggested spots into the source where the call is unambiguous")
    ap.add_argument("--tol", type=float, default=2.0, help="with --overflow: clip tolerance, %% of the FIGURE canvas a label may exceed before it counts as cut off (default 2)")
    args = ap.parse_args()

    files = []
    for p in args.paths:
        files += glob.glob(p)

    if args.overflow:
        return run_overflow(files, tol_frac=args.tol / 100.0, collide=not args.no_collisions,
                            leader_cross=args.leader_cross, suggest=args.suggest, apply=args.apply)
    total_fix = total_flag = 0
    RANK = {"DIM range-suffix": 0, "DIM unit-less": 1, "DIM label-literal": 2,
            "ARCHAEOLOGY label": 3, "FS too small": 4, "NOTES missing-comma": 5,
            "LEADER range-suffix": 6, "NOTES hand-wrapped": 7}
    for path in sorted(set(files)):
        try:
            src = open(path).read()
            findings = analyze(src, path)
        except SyntaxError as ex:
            print(f"  {path}: SKIP (syntax: {ex})")
            continue
        if not findings:
            continue
        findings.sort(key=lambda f: (RANK.get(f.rule, 9), f.line))
        rel = path.replace("src/generators/", "")
        print(f"\n\033[1m{rel}\033[0m")
        for f in findings:
            tag = "\033[32mFIX \033[0m" if f.fixable else "\033[33mflag\033[0m"
            print(f"  {tag} L{f.line:<5} {f.rule:<20} {f.msg}")
            total_fix += f.fixable
            total_flag += (not f.fixable)
        if args.fix:
            new_src, n = apply_fixes(src, findings)
            if n:
                ast.parse(new_src)                     # guard: never write unparseable source
                open(path, "w").write(new_src)
                print(f"  \033[32m→ applied {n} fix(es)\033[0m")

    verb = "applied" if args.fix else "auto-fixable"
    print(f"\n{total_fix} {verb}, {total_flag} flagged for the visual pass (/tidy-labels).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
