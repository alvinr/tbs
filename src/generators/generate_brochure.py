#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_brochure.py -- Build a TBS brochure PDF.

Reads mkdocs.yml for page order, converts each .md source to HTML via the
`markdown` library, then renders a combined PDF via fpdf2.

All editions write into published/assets/ (gitignored build output, not the repo root):
  tbs001 (default) -- the full engineering prospectus -> published/assets/tbs-brochure.pdf
  tbs002           -- a standalone classroom brochure (teacher quick-reference
                      page + the two mini-TBS docs) -> published/assets/tbs-002-brochure.pdf
  proposal         -- the short companion to the full prospectus, also sent with funding applications,
                      held under a page limit (docs/proposal-brochure.md); hosted on the site
                      -> published/assets/tbs-proposal-brochure.pdf

Usage:  python3 generate_brochure.py [--edition tbs001|tbs002|proposal]
"""

import argparse
import functools
import io
import logging
import os
import re
import sys
import datetime

# Suppress fpdf2 font-subsetting warnings (Apple-specific tables: Zapf, bdat, etc.)
logging.getLogger("fpdf.drawing").setLevel(logging.ERROR)
logging.getLogger("fontTools.subset").setLevel(logging.ERROR)
logging.getLogger("fontTools").setLevel(logging.ERROR)

# -- Imports -------------------------------------------------------------------
try:
    import yaml
except ImportError:
    sys.exit("ERROR: PyYAML not installed. Run: python3 -m pip install --user pyyaml")

try:
    import markdown
except ImportError:
    sys.exit("ERROR: markdown not installed. Run: python3 -m pip install --user markdown")

try:
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
except ImportError:
    sys.exit("ERROR: fpdf2 not installed. Run: python3 -m pip install --user fpdf2")

# -- Constants -----------------------------------------------------------------
PROJECT_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MKDOCS_YML   = os.path.join(PROJECT_ROOT, "mkdocs.yml")
DIAGRAMS_DIR = os.path.join(PROJECT_ROOT, "docs", "assets")
ASSETS_DIR   = os.path.join(PROJECT_ROOT, "docs", "assets")
PROPOSAL_ASSETS_DIR = os.path.join(ASSETS_DIR, "proposal")
SITE_URL     = "https://thebigshoebox.org"

# index.md in mkdocs nav is sourced from project-summary.md
NAV_SOURCE_OVERRIDE = {"index.md": "project-summary.md"}

# Released version — single source: RELEASE.md via tbs_version (no stored copy).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbs_constants import PH_F, PH_D, PH_FNO  # noqa: E402
try:
    from tbs_version import current_version
    BROCHURE_VERSION = current_version()
except Exception:
    BROCHURE_VERSION = ""

# Pages that appear in the site nav but are intentionally omitted from the
# brochure PDF (developer reference, not part of the printed engineering set).
BROCHURE_EXCLUDE = {
    # dev/reference + galleries — web-only, not in the printed set
    "component-dependency-map.md", "all-diagrams.md", "engineering-diagrams.md",
    # Phase-1 brochure condensation (2026-07-07): exploratory / superseded / decision-record content
    # stays on the site but is dropped from the prospectus PDF (the live docs are the deep-dive appendix).
    "lens-options.md", "lens-vs-pinhole-exposure.md",                               # optics options not chosen
    "container-transport-options.md", "process-comparison.md",                # alternatives not chosen
    "component-dimension-audit.md",                                           # internal QA audit
    "cost-analysis-report.md",                                                # overlaps project-cost-breakdown
    "operating-manual.md", "subject-composition-report.md",                   # operator procedure — not needed for funding/validation
    "master-shopping-list.md", "chemistry-shopping-list.md",                  # procurement detail (cost-breakdown carries the money story)
    "distortion-renders.md",                                                  # covered in film-plane + tilt-swing reports
    "light-trap-selection.md", "tray-research.md",                            # material-selection research / decision record — web-only
    "wash-water-classification.md",                                           # regulatory research — web-only
    "licensing.md",                                                           # full license is web-only; PDF carries the footer line
}

# ── Brochure editions ────────────────────────────────────────────────────────
# The same pipeline builds three PDFs. `--edition` selects which:
#   tbs001 — the full engineering prospectus, from the mkdocs nav.
#   tbs002 — a standalone classroom brochure: a teacher quick-reference page + the
#            two mini-TBS docs (which still live on the site and in the TBS-001
#            nav, but are dropped from the TBS-001 PDF via `exclude`).
#   proposal — one source file whose level-1 headings are the chapters; the build stops if it
#            passes `max_pages` or `max_mb` (the funder's limits).
# The cover title is shared; each edition sets its subtitle, spec line, output, and
# page source.
COVER_TITLE = "The Big Shoebox Project"
EDITIONS = {
    "tbs001": {
        "output":       "tbs-brochure.pdf",
        "subtitle":     "TBS-001  —  Research & Build Documentation",
        "spec":         f"20 ft ISO Container  ·  Ø{PH_D}mm Pinhole  ·  f/{PH_FNO}  ·  {PH_F:,.0f}mm Focal Length",
        "source":       "nav",
        "exclude":      {"mini-tbs/mini-tbs.md", "mini-tbs/mini-tbs-shopping-list.md"},
        "teacher_page": False,
    },
    "tbs002": {
        "output":       "tbs-002-brochure.pdf",
        "subtitle":     "TBS-002  —  A Pinhole Camera for the Classroom",
        "spec":         "Cardboard Box Camera  ·  Ø0.794mm Pinhole  ·  f/576  ·  457mm Focal Length",
        "source":       "explicit",
        "pages": [
            {"title": "A Pinhole Camera for the Classroom", "src": "docs/mini-tbs/mini-tbs.md",           "section": "TBS-002"},
            {"title": "Shopping List",                      "src": "docs/mini-tbs/mini-tbs-shopping-list.md", "section": "TBS-002"},
        ],
        "teacher_page": True,
    },
    "proposal": {
        "output":       "tbs-proposal-brochure.pdf",
        "subtitle":     "A Room-Sized Pinhole Camera That Travels",
        "spec":         f"20 ft ISO Container  ·  Ø{PH_D}mm Pinhole  ·  f/{PH_FNO}  ·  {PH_F:,.0f}mm Focal Length",
        "source":       "chapters",
        "src":          "docs/proposal-brochure.md",
        "teacher_page": False,
        "max_pages":    75,
        "max_mb":       100,
        "body_pt":      10.5,
        "table_pt":     8.5,
        "link_color":   (25, 80, 150),
    },
}

# Unicode font path (macOS system font with broad Unicode coverage)
# fpdf2 needs a TTF font for characters outside Latin-1
_UNICODE_FONT_PATHS = [
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",  # Linux
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]
_UNICODE_FONT_BOLD_PATHS = [
    "/Library/Fonts/Arial Bold.ttf",
    "/Library/Fonts/Arial.ttf",       # fallback bold using regular
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
_UNICODE_FONT_ITALIC_PATHS = [
    "/Library/Fonts/Arial Italic.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Oblique.ttf",
]
_UNICODE_MONO_PATHS = [
    "/System/Library/Fonts/Menlo.ttc",   # monospace WITH Greek/arrow coverage (code formulas)
    "/Library/Fonts/Andale Mono.ttf",
    "/System/Library/Fonts/Monaco.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
]

def _find_font(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None

UNICODE_FONT_PATH      = _find_font(_UNICODE_FONT_PATHS)
UNICODE_FONT_BOLD_PATH = _find_font(_UNICODE_FONT_BOLD_PATHS)
UNICODE_FONT_ITALIC_PATH = _find_font(_UNICODE_FONT_ITALIC_PATHS)
UNICODE_MONO_PATH      = _find_font(_UNICODE_MONO_PATHS)
USE_UNICODE_FONT       = UNICODE_FONT_PATH is not None

# Repo-bundled IBM Plex — matches the mkdocs Material site (theme font: IBM Plex
# Sans / IBM Plex Mono).  Preferred over the system Unicode font; Arial Unicode
# stays registered as a per-glyph fallback for the few symbols Plex lacks (e.g. ⌀).
_FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_PLEX_SANS = {
    "":   os.path.join(_FONT_DIR, "IBMPlexSans-Regular.ttf"),
    "B":  os.path.join(_FONT_DIR, "IBMPlexSans-Bold.ttf"),
    "I":  os.path.join(_FONT_DIR, "IBMPlexSans-Italic.ttf"),
    "BI": os.path.join(_FONT_DIR, "IBMPlexSans-BoldItalic.ttf"),
}
_PLEX_MONO = os.path.join(_FONT_DIR, "IBMPlexMono-Regular.ttf")
USE_PLEX = all(os.path.exists(p) for p in _PLEX_SANS.values()) and os.path.exists(_PLEX_MONO)

if USE_PLEX or USE_UNICODE_FONT:
    FONT_BODY = "Body"
    FONT_MONO = "Mono" if (USE_PLEX or UNICODE_MONO_PATH) else "Courier"
    print(f"Body font: {'IBM Plex Sans (bundled, matches site)' if USE_PLEX else UNICODE_FONT_PATH}")
else:
    FONT_BODY = "Helvetica"
    FONT_MONO = "Courier"
    print("No Unicode TTF found -- using Helvetica (ASCII-safe mode)")

# Color palette (R, G, B)
C_DARK      = (15,  30,  50)     # near-black navy (cover / section bg)
C_ACCENT    = (220, 80,  30)     # deep orange (headings, rules)
C_WHITE     = (255, 255, 255)
C_LIGHT_BG  = (245, 245, 245)    # code blocks
C_TABLE_HDR = (30,  40,  55)     # table header row bg
C_TABLE_ALT = (235, 240, 248)    # alternating table row bg
C_BODY      = (30,  30,  30)     # body text
C_MUTED     = (100, 100, 110)    # footers / captions
C_RULE      = (160, 160, 170)    # header/footer rules (neutral grey)

PAGE_W   = 210   # A4 mm
PAGE_H   = 297

# ── Page zone model ──────────────────────────────────────────────────────────
# Every page is divided into three fixed zones:
#
#   HEADER ZONE   y = 0  →  HEADER_H      (header text + rule)
#   CONTENT ZONE  y = HEADER_H → PAGE_H - FOOTER_H   (all body content)
#   FOOTER ZONE   y = PAGE_H - FOOTER_H → PAGE_H     (rule + footer text)
#
# fpdf2 enforces this via:
#   M_T = HEADER_H         → cursor starts at top of content zone
#   M_B = FOOTER_H         → auto page break at bottom of content zone
#   header() draws only within [0, HEADER_H)
#   footer() draws only within [PAGE_H - FOOTER_H, PAGE_H]
# ─────────────────────────────────────────────────────────────────────────────
HEADER_H = 16    # reserved header zone (mm)
FOOTER_H = 16    # reserved footer zone (mm)
M_L      = 20    # left margin
M_R      = 20    # right margin
M_T      = HEADER_H   # content starts here
M_B      = FOOTER_H   # auto break triggers here (from bottom)
BODY_W   = PAGE_W - M_L - M_R   # 170mm usable width
CONTENT_H = PAGE_H - HEADER_H - FOOTER_H  # 265mm usable height


# -- Unicode sanitiser (used when no Unicode TTF is available) ----------------

# Comprehensive map of common non-Latin-1 chars to ASCII equivalents
_UNICODE_SUBS = {
    "\u2014": "--",    # em dash
    "\u2013": "-",     # en dash
    "\u2019": "'",     # right single quote
    "\u2018": "'",     # left single quote
    "\u201c": '"',     # left double quote
    "\u201d": '"',     # right double quote
    "\u2026": "...",   # ellipsis
    "\u00b7": "*",     # middle dot
    "\u00d7": "x",     # multiplication sign
    "\u00f7": "/",     # division sign
    "\u00b1": "+/-",   # plus-minus
    "\u00b0": " deg",  # degree
    "\u00b2": "^2",    # superscript 2
    "\u00b3": "^3",    # superscript 3
    "\u00bc": "1/4",   # vulgar fraction 1/4
    "\u00bd": "1/2",   # vulgar fraction 1/2
    "\u00be": "3/4",   # vulgar fraction 3/4
    "\u2248": "~=",    # almost equal
    "\u2260": "!=",    # not equal
    "\u2264": "<=",    # less than or equal
    "\u2265": ">=",    # greater than or equal
    "\u03bc": "u",     # Greek mu (micro)
    "\u03a9": "ohm",   # Greek Omega
    "\u03c0": "pi",    # pi
    "\u00e9": "e",     # e with acute
    "\u00e8": "e",     # e with grave
    "\u00ea": "e",     # e with circumflex
    "\u00e0": "a",     # a with grave
    "\u00e2": "a",     # a with circumflex
    "\u00fc": "u",     # u with umlaut
    "\u00f6": "o",     # o with umlaut
    "\u00e4": "a",     # a with umlaut
    "\u00f1": "n",     # n with tilde
    "\u00ae": "(R)",   # registered
    "\u2122": "(TM)",  # trademark
    "\u00a9": "(C)",   # copyright
    "\u00a3": "GBP",   # pound
    "\u20ac": "EUR",   # euro
    "\u2192": "->",    # right arrow
    "\u2190": "<-",    # left arrow
    "\u2022": "*",     # bullet
    "\u25cf": "*",     # filled circle (bullet)
    "\u2610": "[ ]",   # ballot box
    "\u2611": "[x]",   # ballot box checked
    "\u00a0": " ",     # non-breaking space
    "\u200b": "",      # zero-width space
    "\u26a0": "[!]",   # warning sign
    "\u2705": "[ok]",  # check mark
    "\u2714": "[ok]",  # heavy check mark
    "\u274c": "[x]",   # cross mark
    "\u2603": "*",     # snowman
    "\u2b50": "*",     # star
}

# Glyphs missing from Arial Unicode that must always be substituted
_MISSING_GLYPHS = {
    "\u26a0": "[!]",   # warning sign
    "\u2705": "[ok]",  # check mark button (emoji)
    "\u2714": "[ok]",  # heavy check mark
    "\u274c": "[x]",   # cross mark
}

def _safe(text):
    """Convert text to font-safe string, substituting missing glyphs."""
    # Always substitute glyphs missing from Arial Unicode
    for ch, sub in _MISSING_GLYPHS.items():
        text = text.replace(ch, sub)
    if USE_UNICODE_FONT:
        return text
    for ch, sub in _UNICODE_SUBS.items():
        text = text.replace(ch, sub)
    # Strip any remaining non-Latin-1 characters
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _safe_html(html):
    """Make HTML content safe by replacing unsupported glyphs/entities."""
    # Always substitute glyphs missing from Arial Unicode
    for ch, sub in _MISSING_GLYPHS.items():
        html = html.replace(ch, sub)
    if USE_UNICODE_FONT:
        return html
    # Named HTML entities that expand to non-Latin-1
    html = html.replace("&mdash;", "--")
    html = html.replace("&ndash;", "-")
    html = html.replace("&hellip;", "...")
    html = html.replace("&middot;", "*")
    html = html.replace("&times;", "x")
    html = html.replace("&plusmn;", "+/-")
    html = html.replace("&deg;", " deg")
    html = html.replace("&lsquo;", "'")
    html = html.replace("&rsquo;", "'")
    html = html.replace("&ldquo;", '"')
    html = html.replace("&rdquo;", '"')
    html = html.replace("&nbsp;", " ")
    html = html.replace("&rarr;", "->")
    html = html.replace("&larr;", "<-")
    html = html.replace("&bull;", "*")
    # Numeric entities -- convert common ones
    html = re.sub(r"&#8212;", "--", html)   # em dash
    html = re.sub(r"&#8211;", "-", html)    # en dash
    html = re.sub(r"&#8217;", "'", html)    # right single quote
    html = re.sub(r"&#8216;", "'", html)    # left single quote
    html = re.sub(r"&#8220;", '"', html)    # left double quote
    html = re.sub(r"&#8221;", '"', html)    # right double quote
    html = re.sub(r"&#183;",  "*", html)    # middle dot
    html = re.sub(r"&#215;",  "x", html)    # times
    html = re.sub(r"&#176;",  " deg", html) # degree
    html = re.sub(r"&#960;",  "pi", html)   # pi
    # Apply character-level substitutions inside text nodes
    for ch, sub in _UNICODE_SUBS.items():
        html = html.replace(ch, sub)
    # Strip remaining non-Latin-1
    return html.encode("latin-1", errors="replace").decode("latin-1")


# -- Nav parsing ---------------------------------------------------------------

def parse_nav(mkdocs_yml_path, extra_exclude=frozenset()):
    """
    Flatten mkdocs.yml nav into:
      [{"title": str, "src": str, "section": str|None}, ...]
    Deduplicates by source path (first occurrence wins).
    `extra_exclude` drops additional nav paths for a specific edition (on top of
    the global BROCHURE_EXCLUDE).
    """
    with open(mkdocs_yml_path) as f:
        cfg = yaml.safe_load(f)

    nav   = cfg.get("nav", [])
    pages = []
    seen  = set()

    def _walk(items, current_section):
        for item in items:
            if isinstance(item, dict):
                for key, val in item.items():
                    if isinstance(val, str):
                        # Skip non-markdown nav entries (e.g. the "Printable
                        # Instructions" PDF download link) — the brochure only
                        # renders .md pages.
                        if not val.endswith(".md"):
                            continue
                        if val in BROCHURE_EXCLUDE or val in extra_exclude:
                            continue
                        src_md   = NAV_SOURCE_OVERRIDE.get(val, val)
                        src_path = os.path.join(PROJECT_ROOT, "docs", src_md)
                        if src_md not in seen:
                            seen.add(src_md)
                            pages.append({
                                "title":   key,
                                "src":     src_path,
                                "section": current_section,
                            })
                    elif isinstance(val, list):
                        _walk(val, key)

    # Top-level chapters (Home/Summary, Proposal, Costing) have no nav section; group them
    # under an "Introduction" section so the PDF gives them a section divider, a TOC group,
    # and a header label like every other part. (Brochure-only — the site nav is unaffected.)
    _walk(nav, "Introduction")
    return pages


# -- Markdown to HTML ----------------------------------------------------------

_MD = markdown.Markdown(
    extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"],
)

def _read_doc(name):
    with open(os.path.join(PROJECT_ROOT, "docs", name), encoding="utf-8") as f:
        return f.read()


def expand_proposal_directives(text):
    """Fill `proposal:section FILE | HEADING` with that level-2 section of docs/FILE, and
    `proposal:value FILE | KEY` with the text between KEY's BEGIN/END markers there. A heading or
    key that no longer exists stops the build. `proposal:table` keeps only the table rows of a value."""
    def _section(m):
        name, heading = m.group(1), m.group(2)
        body = re.search(r"(?ms)^## " + re.escape(heading) + r"[ \t]*$(.*?)(?=^## |\Z)", _read_doc(name))
        if not body:
            sys.exit(f"ERROR: section '{heading}' not found in docs/{name}")
        return re.sub(r"(?m)^---[ \t]*$", "", body.group(1)).strip()

    def _value(m):
        name, key = m.group(1), re.escape(m.group(2))
        val = re.search(rf"<!-- BEGIN {key} -->(.*?)<!-- END {key} -->", _read_doc(name), re.DOTALL)
        if not val:
            sys.exit(f"ERROR: value '{m.group(2)}' not found in docs/{name}")
        return val.group(1)

    text = re.sub(r"<!-- proposal:section (\S+) \| (.+?) -->", _section, text)
    text = re.sub(r"<!-- proposal:table (\S+) \| (\S+) -->",
                  lambda m: "\n".join(ln for ln in _value(m).split("\n") if ln.startswith("|")), text)
    return re.sub(r"<!-- proposal:value (\S+) \| (\S+) -->", _value, text)


def proposal_chapters(md_path):
    """Split the proposal source at its level-1 headings into {title, text} chapters."""
    with open(md_path, encoding="utf-8") as f:
        parts = re.split(r"(?m)^# (.+)$", expand_proposal_directives(f.read()))
    return [{"title": parts[i].strip(), "text": parts[i + 1], "src": md_path, "section": None}
            for i in range(1, len(parts), 2)]


def md_to_html(md_path):
    """Read a .md file, return converted HTML body string."""
    if not os.path.exists(md_path):
        return f"<p><em>Source file not found: {md_path}</em></p>"
    with open(md_path, encoding="utf-8") as f:
        text = f.read()
    return md_text_to_html(text)


def md_text_to_html(text):
    # Brochure-only condensation: drop regions wrapped in
    #   <!-- brochure:skip -->  …detail the prospectus omits…  <!-- brochure:endskip -->
    # from the PDF only. The markers are HTML comments, so mkdocs renders the FULL content on the
    # website — the live site stays the complete deep-dive appendix; the PDF carries the condensed set.
    text = re.sub(r"<!--\s*brochure:skip\s*-->.*?<!--\s*brochure:endskip\s*-->", "",
                  text, flags=re.DOTALL)
    # The per-doc copyright/licence line renders in the PAGE FOOTER of the PDF, not inline at the end
    # of each section — strip it here (the website keeps it via the unchanged .md).
    text = re.sub(r"(?m)^.*©[^\n]*Alvin Richards[^\n]*Released under[^\n]*$", "", text)
    _MD.reset()
    return _MD.convert(text)


# -- Image path rewriting ------------------------------------------------------

def resolve_image(name):
    """Return absolute path for an image basename, or None."""
    for d in [DIAGRAMS_DIR, ASSETS_DIR, PROPOSAL_ASSETS_DIR, PROJECT_ROOT]:
        candidate = os.path.join(d, name)
        if os.path.exists(candidate):
            return candidate
    return None


def site_links(html):
    """Point links between reports at the published site, so they work from a PDF."""
    return re.sub(r'href="([\w./-]+?)\.md(#[^"]*)?"',
                  lambda m: f'href="{SITE_URL}/{m.group(1)}/{m.group(2) or ""}"', html)


def figure_info(html):
    """{image path: (caption, full page?)} from each image's alt text and `"full"` title."""
    out = {}
    for tag in re.findall(r"<img\b[^>]*>", html):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        out[attrs.get("src")] = (_decode_html(attrs.get("alt", "")), attrs.get("title") == "full")
    return out


def strip_embeds(html):
    """Remove interactive 3D-model embeds (docs/models3d/viewer.html) — they can't render in a
    static PDF. Drops the frame round the viewer with its 'Open the model full screen' line,
    any stray iframes, and the 'Interactive 3D model — …' lead-in line."""
    html = re.sub(r'<div[^>]*>\s*<iframe[^>]*models3d/viewer\.html[^>]*>\s*</iframe>\s*</div>',
                  "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<p[^>]*>\s*<a[^>]*models3d/viewer\.html[^>]*>[^<]*</a>\s*</p>',
                  "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<iframe\b.*?</iframe>', "", html,
                  flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<p>\s*<strong>Interactive 3D model</strong>.*?</p>', "",
                  html, flags=re.DOTALL | re.IGNORECASE)
    return html


def rewrite_image_srcs(html):
    """
    Rewrite src="assets/<name>" to absolute file paths.
    Removes width/height attrs (fpdf2 scales images itself).
    Strips MathJax/script blocks, LaTeX delimiters, admonition divs, and
    interactive 3D-model embeds.
    """
    html = strip_embeds(html)

    def _replace(m):
        src  = m.group(1)
        name = re.sub(r"[?#].*$", "", src)   # strip query/fragment
        name = re.sub(r"^(\.\./)*assets/", "", name)  # strip assets/ or ../assets/ prefix
        name = os.path.basename(name)  # use basename for subdirectory images
        abs_path = resolve_image(name)
        if abs_path:
            return f'src="{abs_path}"'
        print(f"  [warn] image not found: {name}", file=sys.stderr)
        return f'src="{src}"'

    html = re.sub(r'src="([^"]+)"', _replace, html)
    html = re.sub(r'\s+(?:width|height)="[^"]*"', "", html)

    # Remove script blocks (MathJax etc.)
    html = re.sub(r"<script[^>]*>.*?</script>", "", html,
                  flags=re.DOTALL | re.IGNORECASE)
    # Replace LaTeX/MathJax math blocks with code-styled placeholder
    html = re.sub(r"\\\[.*?\\\]", "<code>[formula -- see online docs]</code>",
                  html, flags=re.DOTALL)
    html = re.sub(r"\\\(.*?\\\)", "<code>[formula]</code>", html, flags=re.DOTALL)
    html = re.sub(r"\[\[.*?\]\]", "<code>[formula -- see online docs]</code>",
                  html, flags=re.DOTALL)
    # Unwrap admonition wrappers
    html = re.sub(r'<div class="admonition[^"]*"[^>]*>', "",
                  html, flags=re.IGNORECASE)
    html = re.sub(r'<p class="admonition-title"[^>]*>.*?</p>', "",
                  html, flags=re.DOTALL | re.IGNORECASE)
    return html


# -- HTML cleanup for fpdf2 ----------------------------------------------------

_TAG_RE = re.compile(r"<[^>]+>")


_IMG_SRC_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"', re.IGNORECASE)


def _decode_html(text):
    """Decode common HTML entities in plain text."""
    text = text.replace("&amp;", "&").replace("&lt;", "<")
    text = text.replace("&gt;", ">").replace("&quot;", '"')
    text = text.replace("&#39;", "'").replace("&nbsp;", " ")
    return " ".join(text.split())


def _parse_table_html(table_html):
    """
    Parse an HTML table into structured data.
    Returns: {"header": [str, ...], "rows": [[str, ...], ...],
              "row_images": [[str|None, ...], ...], "row_bold": [bool, ...]}
    row_images[i][j] is the image path found in that cell, or None.
    header may be empty if the table has no <th> cells.
    """
    header = []
    rows = []
    row_images = []   # parallel to rows
    row_bold = []     # parallel to rows: every filled cell is bold throughout

    def _extract_cell(cell_html):
        """Return (plain_text, img_path_or_None) for a cell."""
        img_m = _IMG_SRC_RE.search(cell_html)
        img_path = img_m.group(1) if img_m else None
        text = _TAG_RE.sub("", cell_html)
        return _decode_html(text), img_path

    # Check for <thead> — its <tr> cells become the header
    thead_m = re.search(r"<thead[^>]*>(.*?)</thead>", table_html,
                        flags=re.DOTALL | re.IGNORECASE)
    if thead_m:
        for cell_m in re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>",
                                  thead_m.group(1),
                                  flags=re.DOTALL | re.IGNORECASE):
            text, _ = _extract_cell(cell_m.group(1))
            header.append(text)

    # Body rows come from <tbody> if present, else the whole table
    tbody_m = re.search(r"<tbody[^>]*>(.*?)</tbody>", table_html,
                        flags=re.DOTALL | re.IGNORECASE)
    body_html = tbody_m.group(1) if tbody_m else table_html

    for tr_m in re.finditer(r"<tr[^>]*>(.*?)</tr>", body_html,
                            flags=re.DOTALL | re.IGNORECASE):
        if thead_m and not tbody_m and tr_m.end() <= thead_m.end():
            continue
        cells = []
        imgs = []
        bold = []
        has_th = bool(re.search(r"<th[\s>]", tr_m.group(1), re.IGNORECASE))
        for cell_m in re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>",
                                  tr_m.group(1),
                                  flags=re.DOTALL | re.IGNORECASE):
            text, img = _extract_cell(cell_m.group(1))
            cells.append(text)
            imgs.append(img)
            if text.strip():
                bold.append(not _TAG_RE.sub("", re.sub(r"<strong>.*?</strong>", "", cell_m.group(1), flags=re.DOTALL)).strip())
        if not cells:
            continue
        if has_th and not header:
            header = cells
        else:
            rows.append(cells)
            row_images.append(imgs)
            row_bold.append(bool(bold) and all(bold))

    return {"header": header, "rows": rows, "row_images": row_images, "row_bold": row_bold}


def _extract_tables(html):
    """
    Pull all <table>...</table> blocks out of the HTML.
    Replace each with a marker <!--TABLE:n-->.
    Returns (modified_html, [table_data, ...]).
    """
    tables = []
    def _replace(m):
        tdata = _parse_table_html(m.group(0))
        if not tdata["header"] and not tdata["rows"]:
            return ""
        idx = len(tables)
        tables.append(tdata)
        return f"<!--TABLE:{idx}-->"

    html = re.sub(r"<table[^>]*>.*?</table>", _replace, html,
                  flags=re.DOTALL | re.IGNORECASE)
    return html, tables


def _flatten_lists(html):
    """
    Convert <ol>/<ul> lists to <br>-separated lines with manual
    numbering/bullets.  Uses <br> instead of <p> to avoid paragraph
    margin spacing that can push content past the auto page break
    threshold without triggering a break check.
    """
    def _replace_ol(m):
        inner = m.group(1)
        items = re.findall(r"<li[^>]*>(.*?)</li>", inner,
                           flags=re.DOTALL | re.IGNORECASE)
        lines = []
        for i, item in enumerate(items, 1):
            text = re.sub(r"\s+", " ", re.sub(r"</?p\b[^>]*>", " ", item)).strip()
            lines.append(f"{i}. {text}")
        return "<br>\n".join(lines) + "<br>\n"

    def _replace_ul(m):
        inner = m.group(1)
        items = re.findall(r"<li[^>]*>(.*?)</li>", inner,
                           flags=re.DOTALL | re.IGNORECASE)
        lines = []
        for item in items:
            text = re.sub(r"\s+", " ", re.sub(r"</?p\b[^>]*>", " ", item)).strip()
            # Task-list items (`- [ ]` / `- [x]`) already carry their own checkbox marker — render it
            # as-is instead of prefixing the "•" bullet.
            if re.match(r"\[[ xX]\]", text):
                lines.append(text)
            else:
                lines.append(f"•  {text}")
        return "<br>\n".join(lines) + "<br>\n"

    # Process nested lists inside-out (deepest first)
    for _ in range(5):   # max nesting depth
        prev = html
        html = re.sub(r"<ol[^>]*>(.*?)</ol>", _replace_ol, html,
                       flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r"<ul[^>]*>(.*?)</ul>", _replace_ul, html,
                       flags=re.DOTALL | re.IGNORECASE)
        if html == prev:
            break
    return html


def _clean_html_for_fpdf(html):
    """
    Simplify HTML so fpdf2's write_html handles it gracefully:
    - Extract HTML tables (replaced with markers, rendered separately)
    - Unwrap unsupported block containers
    - Strip class/id/style attributes
    - Remove HTML comments
    """

    for tag in ("details", "summary", "figure", "figcaption", "nav",
                "aside", "section", "article", "main", "header",
                "footer", "div", "blockquote"):
        html = re.sub(rf"<{tag}(?:\s[^>]*)?>", "", html, flags=re.IGNORECASE)
        html = re.sub(rf"</{tag}>", "", html, flags=re.IGNORECASE)

    # Strip <hr> — markdown --- separators are unnecessary in a brochure
    html = re.sub(r"<hr\s*/?>", "", html, flags=re.IGNORECASE)

    # Convert <ol>/<ul> lists to br-separated lines — fpdf2's list rendering
    # inherits heading style for number/bullet prefixes, producing wrong
    # color and font size.  Manual numbering avoids this entirely.
    html = _flatten_lists(html)


    def _strip_attrs(m):
        tag_full = m.group(0)
        tag_full = re.sub(r'\s+(?:class|id|style)="[^"]*"', "", tag_full)
        tag_full = re.sub(r"\s+(?:class|id|style)='[^']*'", "", tag_full)
        return tag_full

    html = re.sub(r"<[a-zA-Z][^>]*>", _strip_attrs, html)
    # In-page links (#anchor) become plain text: the ids are stripped above, so the PDF has no named destination
    # for them (fpdf2 >= 2.8.5 refuses an unresolved one).
    html = re.sub(r"<a\s+href=\"#[^\"]*\"[^>]*>(.*?)</a>", r"\1", html, flags=re.DOTALL | re.IGNORECASE)
    # Substitute glyphs missing from Arial Unicode (emoji etc.)
    for ch, sub in _MISSING_GLYPHS.items():
        html = html.replace(ch, sub)
    # Normalize the explicit page-break directive to a bare marker the chapter
    # renderer acts on (see chapter_body). `<!-- brochure:pagebreak -->` in a .md
    # forces the following content onto a fresh page in the PDF; it is an HTML
    # comment, so the website renders nothing there.
    html = re.sub(r"<!--\s*brochure:pagebreak\s*-->", "<!--PAGEBREAK-->", html,
                  flags=re.IGNORECASE)
    # Remove HTML comments but preserve <!--TABLE:n--> and <!--PAGEBREAK--> markers
    html = re.sub(r"<!--(?!TABLE:\d+|PAGEBREAK).*?-->", "", html, flags=re.DOTALL)
    html = re.sub(r"\n{3,}", "\n\n", html)
    return html


# -- Print images --------------------------------------------------------------

def _flatten(img):
    """RGB copy of an image, transparency on white."""
    from PIL import Image as PILImage
    if img.mode == "P":
        img = img.convert("RGBA")
    if img.mode in ("RGBA", "LA"):
        bg = PILImage.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        return bg
    return img.convert("RGB")


def _image_size(path):
    from PIL import Image as PILImage
    PILImage.MAX_IMAGE_PIXELS = None
    with PILImage.open(path) as img:
        return img.size


@functools.lru_cache(maxsize=None)
def _print_image(path, width_mm, dpi=300):
    """The image at no more than `dpi` for its printed width: JPEG stays JPEG, drawings stay lossless."""
    from PIL import Image as PILImage
    img = PILImage.open(path)
    fmt = "JPEG" if img.format == "JPEG" else "PNG"
    img = _flatten(img)
    w = round(width_mm / 25.4 * dpi)
    if img.width > w:
        img = img.resize((w, round(img.height * w / img.width)), PILImage.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format=fmt, **({"quality": 90} if fmt == "JPEG" else {}))
    return buf.getvalue()


# -- PDF builder ---------------------------------------------------------------

from fpdf.html import HTML2FPDF as _HTML2FPDF


class _AiryHTML2FPDF(_HTML2FPDF):
    """Open up write_html's leading + add a small paragraph gap so the PDF reads
    like the site instead of a wall of dense text.  fpdf2 defaults body paragraphs
    to line_height=1.0 with no bottom margin; the Material theme renders at ~1.6.
    Moderate ~1.35x here — noticeably airier but still compact."""

    _BODY_LINE_HEIGHT = 1.5

    def _new_paragraph(self, align=None, line_height=1.0, top_margin=0,
                       bottom_margin=0, indent=0, bullet=""):
        is_heading = bool(getattr(self, "heading_level", 0))
        prev_heading = getattr(self, "_ai_prev_heading", False)
        # Only touch the untagged default (1.0); leave explicit CSS/table
        # line-heights (e.g. TABLE_LINE_HEIGHT=1.3) alone. Headings stay tight.
        if line_height == 1.0:
            line_height = 1.2 if is_heading else self._BODY_LINE_HEIGHT
        # Small gap after body paragraphs; headings keep their (reduced) tag b_margin
        # so the blank space AFTER a heading title is minimal.
        if not bottom_margin and not is_heading:
            bottom_margin = self.font_size_pt / self.pdf.k * 0.4
        # A heading directly under another heading (e.g. "### What" right below "## 2. …"):
        # tighten its TOP margin so it sits close, like body text does under a heading —
        # instead of the full heading t_margin that leaves a big gap between stacked titles.
        if is_heading and prev_heading and top_margin:
            top_margin = self.font_size_pt / self.pdf.k * 0.2
        self._ai_prev_heading = is_heading
        return super()._new_paragraph(
            align=align, line_height=line_height, top_margin=top_margin,
            bottom_margin=bottom_margin, indent=indent, bullet=bullet)


class BrochurePDF(FPDF):

    HTML2FPDF_CLASS = _AiryHTML2FPDF

    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(M_L, M_T, M_R)
        self.set_auto_page_break(auto=True, margin=M_B)
        self._current_chapter = ""
        self._suppress_chrome = False   # when True, suppress header/footer
        self._suppress_header = False   # when True, no header on the page being started
        self.edition = EDITIONS["tbs001"]   # cover strings; overridden per edition in main()
        self.figures = {}       # image path -> (caption, full page?); empty = caption by file name
        self._floats = []       # full-page figures waiting for the next page break
        self.toc_log = []       # (level, title, page) as rendered
        self.toc_pages = []     # toc_log of the previous pass, printed in the contents

        # Register Unicode fonts if available
        # All four variants must be registered so write_html never hits
        # an undefined "bodyBI" / "bodyB" / "bodyI" font error.
        if USE_PLEX:
            # IBM Plex — matches the site. True R/B/I/BI faces (no faux-bold).
            for style, path in _PLEX_SANS.items():
                self.add_font("Body", style, path)
            for style in ("", "B", "I", "BI"):
                self.add_font("Mono", style, _PLEX_MONO)
            # Per-glyph fallback for symbols IBM Plex lacks (e.g. ⌀)
            if UNICODE_FONT_PATH:
                self.add_font("Fallback", "", UNICODE_FONT_PATH)
                self.set_fallback_fonts(["Fallback"], exact_match=False)
        elif USE_UNICODE_FONT:
            self.add_font("Body", "",   UNICODE_FONT_PATH)
            bold_path   = UNICODE_FONT_BOLD_PATH   or UNICODE_FONT_PATH
            italic_path = UNICODE_FONT_ITALIC_PATH or UNICODE_FONT_PATH
            self.add_font("Body", "B",  bold_path)
            self.add_font("Body", "I",  italic_path)
            self.add_font("Body", "BI", bold_path)   # BI uses bold face
            if UNICODE_MONO_PATH:
                self.add_font("Mono", "",   UNICODE_MONO_PATH)
                self.add_font("Mono", "B",  UNICODE_MONO_PATH)
                self.add_font("Mono", "I",  UNICODE_MONO_PATH)
                self.add_font("Mono", "BI", UNICODE_MONO_PATH)

    # -- Full-page figures -----------------------------------------------------

    def add_page(self, *args, **kwargs):
        """Place any waiting full-page figures before starting the next page, so a drawing never
        leaves the text page before it half empty."""
        if self._floats:
            font = (self.font_family, self.font_style, self.font_size_pt)
            self.flush_floats()
            self.set_font(*font)
            self.set_text_color(*C_BODY)
            kwargs.setdefault("orientation", "P")
        super().add_page(*args, **kwargs)

    def flush_floats(self):
        queue, self._floats = self._floats, []
        for path, caption in queue:
            self._render_full_page(path, caption)

    def _render_full_page(self, path, caption):
        w_px, h_px = _image_size(path)
        self._suppress_header = True
        super().add_page(orientation="L" if w_px > h_px else "P")
        self._suppress_header = False
        self.set_auto_page_break(auto=False)
        box_w, box_h = self.w - 24, self.h - FOOTER_H - 24
        scale = min(box_w / w_px, box_h / h_px)
        w, h = w_px * scale, h_px * scale
        self.image(io.BytesIO(_print_image(path, w)), x=(self.w - w) / 2, y=10 + (box_h - h) / 2, w=w, h=h)
        self.set_xy(M_L, self.h - FOOTER_H - 11)
        self.set_font(FONT_BODY, "I", 9)
        self.set_text_color(*C_MUTED)
        self.multi_cell(self.w - M_L - M_R, 4.5, _safe(caption), align="C")
        self.set_auto_page_break(auto=True, margin=M_B)

    # -- Auto page break override ---------------------------------------------

    def accept_page_break(self):
        """Force portrait on auto page breaks (landscape is image-only)."""
        from fpdf.enums import PageOrientation
        if self.cur_orientation == PageOrientation.LANDSCAPE:
            self.add_page(orientation="P")
            return False   # we already added the page
        return True        # let fpdf2 handle normally

    # -- Header / Footer -------------------------------------------------------

    def header(self):
        """Draw within HEADER ZONE [y=0 .. HEADER_H]. Content starts below."""
        if self._suppress_chrome or self._suppress_header:
            return
        # Text at y=4, rule at y=HEADER_H-3 (leaves 3mm gap before content)
        self.set_font(FONT_BODY, "I", 7)
        self.set_text_color(*C_MUTED)
        self.set_xy(M_L, 4)
        self.cell(0, 5, _safe("The Big Shoebox Project  --  TBS-001"),
                  align="L")
        rule_y = HEADER_H - 3
        self.set_draw_color(*C_RULE)
        self.set_line_width(0.4)
        self.line(M_L, rule_y, PAGE_W - M_R, rule_y)

    def footer(self):
        """Draw within FOOTER ZONE [PAGE_H - FOOTER_H .. PAGE_H]."""
        if self._suppress_chrome:
            return
        cur_page_w = self.w
        cur_page_h = self.h
        cur_body_w = cur_page_w - M_L - M_R
        # Rule 3mm into footer zone, text below it
        rule_y = cur_page_h - FOOTER_H + 3
        self.set_draw_color(*C_RULE)
        self.set_line_width(0.3)
        self.line(M_L, rule_y, cur_page_w - M_R, rule_y)
        self.set_xy(M_L, rule_y + 2)
        self.set_font(FONT_BODY, "I", 7)
        self.set_text_color(*C_MUTED)
        # Three overlaid full-width cells → copyright left, version centered, chapter/page right.
        y = rule_y + 2
        self.set_xy(M_L, y)
        self.cell(cur_body_w, 5,
                  _safe("© 2026-2027 Alvin Richards — Released under GNU AGPLv3"), align="L")
        if BROCHURE_VERSION:
            self.set_xy(M_L, y)
            self.cell(cur_body_w, 5, _safe(f"v{BROCHURE_VERSION}"), align="C")
        self.set_xy(M_L, y)
        self.cell(cur_body_w, 5,
                  _safe(f"{self._current_chapter}   Page {self.page_no()}"), align="R")

    # -- Cover page ------------------------------------------------------------

    def cover_page(self, pages):
        self._suppress_chrome = True
        self.set_auto_page_break(auto=False)
        # Zero the page margins for the cover so every align="C" cell centers on the FULL
        # page width. Otherwise ln()/new_x=LMARGIN leave x at the 20mm left margin and the
        # lines after the first render shifted right of center.
        self.set_left_margin(0)
        self.set_right_margin(0)
        self.add_page()
        self.set_fill_color(*C_DARK)
        self.rect(0, 0, PAGE_W, PAGE_H, "F")

        logo_path = resolve_image("logo-final.png")
        if logo_path:
            logo_w = 60
            self.image(logo_path, x=(PAGE_W - logo_w) / 2, y=50,
                       w=logo_w, keep_aspect_ratio=True)

        y_title = 135 if logo_path else 90
        self.set_font(FONT_BODY, "B", 28)
        self.set_text_color(*C_WHITE)
        self.set_xy(0, y_title)
        self.cell(PAGE_W, 14, _safe(COVER_TITLE), align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_font(FONT_BODY, "", 14)
        self.set_text_color(*C_ACCENT)
        self.cell(PAGE_W, 8,
                  _safe(self.edition["subtitle"]),
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.ln(4)
        self.set_draw_color(*C_ACCENT)
        self.set_line_width(0.8)
        cx = PAGE_W / 2
        self.line(cx - 40, self.get_y(), cx + 40, self.get_y())
        self.ln(6)

        self.set_font(FONT_BODY, "", 10)
        self.set_text_color(*C_WHITE)
        self.cell(PAGE_W, 6,
                  _safe(self.edition["spec"]),
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.ln(4)
        self.set_font(FONT_BODY, "I", 9)
        self.set_text_color(*C_MUTED)
        self.cell(PAGE_W, 6,
                  _safe(f"Generated {datetime.date.today().strftime('%B %d, %Y')}"),
                  align="C")

        self.set_xy(0, PAGE_H - 30)
        self.set_font(FONT_BODY, "", 8)
        self.set_text_color(100, 120, 140)
        self.cell(PAGE_W, 6,
                  _safe(f"{len(pages)} chapters  ·  thebigshoebox.org"),
                  align="C")

        self.set_auto_page_break(auto=True, margin=M_B)
        self.set_left_margin(M_L)
        self.set_right_margin(M_R)
        self._suppress_chrome = False

    # -- TOC page --------------------------------------------------------------

    def toc_page(self, pages):
        self._suppress_chrome = True
        self.add_page()
        self.set_fill_color(*C_DARK)
        self.rect(0, 0, PAGE_W, 28, "F")
        self.set_font(FONT_BODY, "B", 18)
        self.set_text_color(*C_WHITE)
        self.set_xy(M_L, 8)
        self.cell(BODY_W, 12, "Table of Contents", align="L")

        self.set_y(34)
        if self.toc_pages:
            self._toc_with_pages()
            self._suppress_chrome = False
            return
        current_section = None
        ch_num = 0

        for p in pages:
            if p["section"] != current_section:
                current_section = p["section"]
                if current_section:
                    self.ln(3)
                    self.set_font(FONT_BODY, "B", 9)
                    self.set_text_color(*C_ACCENT)
                    self.set_x(M_L)
                    self.cell(BODY_W, 5,
                              _safe(current_section.upper()), align="L",
                              new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                    self.set_draw_color(*C_ACCENT)
                    self.set_line_width(0.2)
                    self.line(M_L, self.get_y(), PAGE_W - M_R, self.get_y())
                    self.ln(1)

            ch_num += 1
            self.set_font(FONT_BODY, "", 9)
            self.set_text_color(*C_BODY)
            indent = M_L + (4 if p["section"] else 0)
            self.set_x(indent)
            self.cell(8, 5, f"{ch_num}.", align="L")
            self.cell(BODY_W - 8, 5, _safe(p["title"]), align="L",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self._suppress_chrome = False

    def _toc_with_pages(self):
        for level, title, page in self.toc_pages:
            top = level == 1
            if top:
                self.ln(2.5)
            self.set_font(FONT_BODY, "B" if top else "", 10.5 if top else 9.5)
            self.set_text_color(*(C_DARK if top else C_BODY))
            self.set_x(M_L + (0 if top else 5))
            link = self.add_link(page=page)
            self.cell(BODY_W - 20 - (0 if top else 5), 5, _safe(title), align="L", link=link)
            self.cell(20, 5, str(page), align="R", link=link, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # -- "For Teachers" quick-reference page (TBS-002 edition only) -------------

    def teacher_summary_page(self):
        """A one-page at-a-glance so a teacher can size up the project in 30 seconds.
        Values are drawn from mini-tbs.md (§1, §5, §10) and the shopping list."""
        self._suppress_chrome = True
        self.add_page()
        self.set_fill_color(*C_DARK)
        self.rect(0, 0, PAGE_W, 28, "F")
        self.set_font(FONT_BODY, "B", 18)
        self.set_text_color(*C_WHITE)
        self.set_xy(M_L, 8)
        self.cell(BODY_W, 12, "For Teachers — At a Glance", align="L")

        self.set_xy(M_L, 32)
        self.set_font(FONT_BODY, "I", 9)
        self.set_text_color(*C_MUTED)
        self.multi_cell(BODY_W, 5,
                        _safe("Everything you need to decide whether this fits your class. "
                              "The full teaching guide and build follow."), align="L")

        rows = [
            ("What students make",
             "A cyanotype (Prussian-blue) pinhole photograph — a real lensless camera image, "
             "developed in nothing but plain water."),
            ("Ages",
             "K–5 through college. The build and chemistry scale with the grade; for younger classes "
             "the teacher handles all chemistry and students compose, expose, and wash."),
            ("Time",
             "Build once (~1–2 hours; the camera is reusable for years). Each printing session is "
             "~30 min hands-on + 10–40 min unattended exposure + ~15 min wash — one class period "
             "plus an exposure window."),
            ("Group size",
             "2–4 students per camera; a class set is one or two cameras run in rotation."),
            ("Space & tools",
             "A normal classroom, a sunny outdoor spot, and a sink. No darkroom required."),
            ("Cost",
             "~$108–165 for the camera and the first ~20 prints; about $6–10 per print in "
             "consumables thereafter."),
            ("Curriculum",
             "Physics (light & optics) · Chemistry (an iron redox reaction) · Math (pinhole-size "
             "& exposure formulas) · Art & history (composition; the 1842 “blueprint”)."),
        ]

        self.set_y(46)
        label_w = 34
        for label, value in rows:
            y0 = self.get_y()
            self.set_xy(M_L, y0)
            self.set_font(FONT_BODY, "B", 9.5)
            self.set_text_color(*C_ACCENT)
            self.multi_cell(label_w, 5, _safe(label), align="L")
            self.set_xy(M_L + label_w, y0)
            self.set_font(FONT_BODY, "", 9.5)
            self.set_text_color(*C_BODY)
            self.multi_cell(BODY_W - label_w, 5, _safe(value), align="L")
            self.set_y(max(self.get_y(), y0 + 5) + 3)

        # Safety-at-a-glance callout: accent rule + bar, robust to text height.
        self.ln(2)
        y_start = self.get_y()
        self.set_draw_color(*C_ACCENT)
        self.set_line_width(0.4)
        self.line(M_L, y_start, PAGE_W - M_R, y_start)
        self.set_xy(M_L + 4, y_start + 3)
        self.set_font(FONT_BODY, "B", 10)
        self.set_text_color(*C_ACCENT)
        self.cell(BODY_W - 4, 6, "Safety at a glance", align="L",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_x(M_L + 4)
        self.set_font(FONT_BODY, "", 9)
        self.set_text_color(*C_BODY)
        self.multi_cell(BODY_W - 8, 5,
            _safe("Cyanotype is among the lowest-hazard photographic chemistries. The teacher weighs "
                  "and dissolves the dry powders wearing nitrile gloves and eye protection; students "
                  "handle only the diluted working solution, and only from middle school up. The formula "
                  "is iron-only, and neither reagent is classified as a carcinogen. "
                  "Never mix potassium ferricyanide with acids. The finished, washed print is inert "
                  "and safe to touch."), align="L")
        y_end = self.get_y() + 2
        self.set_fill_color(*C_ACCENT)
        self.rect(M_L, y_start, 1.5, y_end - y_start, "F")
        self.set_draw_color(*C_ACCENT)
        self.line(M_L, y_end, PAGE_W - M_R, y_end)

        self._suppress_chrome = False

    # -- Section break page ----------------------------------------------------

    def section_break(self, section_name):
        self._suppress_chrome = True
        self.add_page()
        self.set_fill_color(*C_DARK)
        self.rect(0, 0, PAGE_W, PAGE_H, "F")

        mid_y = (PAGE_H - 30) / 2
        self.set_draw_color(*C_ACCENT)
        self.set_line_width(1.0)
        self.line(M_L, mid_y - 8, PAGE_W - M_R, mid_y - 8)

        self.set_xy(M_L, mid_y)
        self.set_font(FONT_BODY, "B", 24)
        self.set_text_color(*C_WHITE)
        self.cell(BODY_W, 14, _safe(section_name), align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        rule_y = self.get_y() + 4
        self.line(M_L, rule_y, PAGE_W - M_R, rule_y)
        self._suppress_chrome = False

    # -- Chapter header --------------------------------------------------------

    def chapter_header(self, num, title, section):
        # add_page() draws the footer of the page being left: a dark section page must not get one
        self._suppress_chrome = bool(section)
        self._suppress_header = True    # no header on chapter title pages
        self.add_page()
        self._suppress_chrome = self._suppress_header = False
        self._current_chapter = title
        self.toc_log.append((1, title, self.page_no()))
        self.set_y(M_T + 2)

        if section:
            self.set_font(FONT_BODY, "I", 8)
            self.set_text_color(*C_MUTED)
            self.set_x(M_L)
            self.cell(BODY_W, 5, _safe(section), align="L",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_font(FONT_BODY, "B", 11)
        self.set_text_color(*C_ACCENT)
        self.set_x(M_L)
        self.cell(BODY_W, 6, f"Chapter {num}", align="L",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_font(FONT_BODY, "B", 18)
        self.set_text_color(*C_DARK)
        self.set_x(M_L)
        self.multi_cell(BODY_W, 9, _safe(title), align="L")

        self.set_draw_color(*C_ACCENT)
        self.set_line_width(0.6)
        self.line(M_L, self.get_y() + 1, PAGE_W - M_R, self.get_y() + 1)
        self.ln(6)

    # -- Chapter body ----------------------------------------------------------

    def chapter_body(self, html):
        """
        Render chapter HTML body.

        Tables are extracted and rendered via _render_table (fpdf2 primitives).
        Standalone images (<p><img></p>) are rendered as full-page figures.
        Everything else goes through write_html.
        """
        # Extract tables first (before general cleanup removes their markers)
        html, tables = _extract_tables(html)
        html = _clean_html_for_fpdf(html)
        if not USE_UNICODE_FONT:
            html = _safe_html(html)

        # Split at standalone images, preserving order
        segments = _split_at_images(html)

        for seg_html, img_path in segments:
            # ── text segment (may contain <!--TABLE:n--> markers) ────────────
            if seg_html.strip():
                # Ensure text is rendered on a portrait page
                from fpdf.enums import PageOrientation
                if self.cur_orientation == PageOrientation.LANDSCAPE:
                    self.add_page(orientation="P")
                # Honor explicit page breaks (<!-- brochure:pagebreak -->) first,
                # then interleave text and tables within each break-delimited block.
                for bi, block in enumerate(re.split(r"<!--PAGEBREAK-->", seg_html)):
                    if bi > 0:
                        self.add_page()
                    if not block.strip():
                        continue
                    # Split on table markers to interleave text and tables
                    parts = re.split(r"<!--TABLE:(\d+)-->", block)
                    # parts alternates: text, table_idx, text, table_idx, text ...
                    for pi, part in enumerate(parts):
                        if pi % 2 == 0:
                            # Text fragment — render via write_html
                            if part.strip():
                                self._render_html_with_heading_breaks(
                                    part, tables)
                        else:
                            # Table marker — render the extracted table
                            tidx = int(part)
                            if tidx < len(tables):
                                self._render_table(tables[tidx])

            # ── full-page image ───────────────────────────────────────────────
            if img_path:
                caption, full = self.figures.get(img_path, (None, False))
                if full:
                    self._floats.append((img_path, caption))
                else:
                    self._render_image_page(img_path, caption=caption)

    # -- Heading-aware HTML renderer -------------------------------------------

    # Minimum space (mm) required below a heading on the same page.
    # If less than this remains, break to the next page first.
    _HEADING_KEEP_MM = 35   # heading + ~4 lines of body text

    _HEADING_SPLIT_RE = re.compile(
        r'(<h[1-6][\s>])', re.IGNORECASE,
    )

    def _render_html_with_heading_breaks(self, html, tables):
        """
        Render an HTML fragment via write_html, but split at headings
        and insert page breaks to prevent orphaned headings at page bottom.

        For each heading fragment, measure its full height via dry_run.
        If the block fits on a fresh page but not in the remaining space,
        break first so the heading + its content stay together.
        """
        # Split HTML at heading tags, keeping the delimiter with the
        # fragment that follows it (the heading's own block).
        pieces = self._HEADING_SPLIT_RE.split(html)
        # pieces: [before_first_heading, '<h2 ', rest, '<h3 ', rest, ...]
        # Re-join: first piece is standalone, then pairs of (tag_start, rest)
        fragments = [pieces[0]] if pieces else []
        for i in range(1, len(pieces), 2):
            # Re-attach the heading tag start to its content
            if i + 1 < len(pieces):
                fragments.append(pieces[i] + pieces[i + 1])
            else:
                fragments.append(pieces[i])

        # Merge a heading-only fragment (a heading with no body before the next heading) into the
        # following fragment, so a subheading stacked directly under a section heading renders in the
        # same write_html — that lets the subclass tighten its top margin (see _new_paragraph) instead
        # of leaving a big gap between the two titles.
        merged = []
        for frag in fragments:
            if merged and self._HEADING_SPLIT_RE.match(merged[-1]) and self._HEADING_SPLIT_RE.match(frag):
                prev_body = re.sub(r"<h[1-6][^>]*>.*?</h[1-6]>", "", merged[-1],
                                   flags=re.DOTALL | re.IGNORECASE).strip()
                if not prev_body:
                    merged[-1] += frag
                    continue
            merged.append(frag)
        fragments = merged

        tag_styles = _build_tag_styles(self.body_pt, self.edition.get("link_color", C_BODY))
        page_bottom = PAGE_H - FOOTER_H

        for frag in fragments:
            if not frag.strip():
                continue

            # If this fragment starts with a heading, measure its height
            # and break to a new page if it won't fit but would fit on
            # a fresh page.
            if self._HEADING_SPLIT_RE.match(frag):
                remaining = page_bottom - self.get_y()
                # Measure fragment height via dry_run write_html
                frag_h = self._measure_html_height(frag, tag_styles)
                # If it won't fit here but WOULD fit on a full page, break
                if frag_h > remaining and frag_h <= CONTENT_H:
                    self.add_page()
                # Fallback: if it won't even fit a full page, at least
                # ensure minimum keep space for the heading itself
                elif remaining < self._HEADING_KEEP_MM:
                    self.add_page()
                h2 = re.match(r"<h2[^>]*>(.*?)</h2>", frag, re.DOTALL | re.IGNORECASE)
                if h2:
                    self.toc_log.append((2, _decode_html(_TAG_RE.sub("", h2.group(1))), self.page_no()))

            self._render_paras(frag, tag_styles)

    @property
    def body_pt(self):
        return self.edition.get("body_pt", 9)

    def _render_paras(self, html, tag_styles):
        """
        Split HTML at </p> boundaries and render each paragraph via
        write_html with an explicit page-break check between them.
        fpdf2's <p> margin spacing can push the cursor past the auto
        page break threshold, so we verify position after every chunk.
        """
        page_bottom = PAGE_H - FOOTER_H
        # Split at </p> but keep the closing tag with its paragraph
        chunks = re.split(r'(</p>)', html, flags=re.IGNORECASE)
        # Re-join: pairs of (content, </p>) plus possible trailing text
        paragraphs = []
        buf = ""
        for chunk in chunks:
            buf += chunk
            if re.match(r'</p>', chunk, re.IGNORECASE):
                paragraphs.append(buf)
                buf = ""
        if buf.strip():
            paragraphs.append(buf)

        for para in paragraphs:
            if not para.strip():
                continue
            # Measure paragraph height and break preemptively if it
            # won't fit in remaining space.  This prevents write_html
            # from drawing text into the footer zone.
            para_h = self._measure_html_height(para, tag_styles)
            remaining = page_bottom - self.get_y()
            if para_h > remaining or remaining < 8:
                # Break unless para won't fit even on a fresh page
                if para_h <= CONTENT_H:
                    self.add_page()
            self.set_font(FONT_BODY, "", self.body_pt)
            self.set_text_color(*C_BODY)
            self.set_x(M_L)
            try:
                self.write_html(para, tag_styles=tag_styles)
            except Exception as e:
                print(f"  [warn] HTML render error: {e}",
                      file=sys.stderr)
                plain = re.sub(r"<[^>]+>", " ", para)
                plain = re.sub(r"\s+", " ", plain).strip()
                if self.page == 0:
                    self.add_page()
                self.set_font(FONT_BODY, "", self.body_pt)
                self.set_text_color(*C_BODY)
                self.set_x(M_L)
                self.multi_cell(BODY_W, 5, plain[:8000])
            # Safety net: if margin spacing still pushed cursor past
            # the content zone, force a break.
            if self.get_y() > page_bottom:
                self.add_page()

    def _measure_html_height(self, html_frag, tag_styles):
        """Estimate height of an HTML fragment without rendering.

        Counts lines by stripping tags and measuring text width against
        BODY_W, plus extra height for headings and paragraph spacing.
        """
        # Strip tags to get plain text
        plain = re.sub(r"<[^>]+>", " ", html_frag)
        plain = re.sub(r"\s+", " ", plain).strip()
        if not plain:
            return 0
        # Measure total text width
        self.set_font(FONT_BODY, "", self.body_pt)
        tw = self.get_string_width(plain)
        n_lines = max(1, int(tw / BODY_W + 0.99))
        line_h = 5.0 * self.body_pt / 9  # approximate line height
        # Add height for headings (larger font + spacing)
        n_headings = len(re.findall(r"<h[1-6][\s>]", html_frag, re.IGNORECASE))
        heading_extra = n_headings * 8  # extra space per heading
        # Add height for paragraph breaks
        n_paras = len(re.findall(r"<p[\s>]", html_frag, re.IGNORECASE))
        para_extra = n_paras * 3  # spacing between paragraphs
        return n_lines * line_h + heading_extra + para_extra

    # -- Table renderer (drawn with fpdf2 primitives) --------------------------

    def _render_table(self, tdata):
        """
        Draw a table using fpdf2 rect/cell primitives.
        - Dark header row with white bold text
        - Alternating light/white body rows
        - Thin border lines
        - Auto column widths proportional to content
        - Wraps cell text with multi_cell for long content
        - Page breaks between rows when needed
        """
        header = tdata["header"]
        rows = tdata["rows"]
        if not header and not rows:
            return

        n_cols = max(
            len(header) if header else 0,
            max((len(r) for r in rows), default=0),
        )
        if n_cols == 0:
            return

        all_rows = ([header] if header else []) + rows
        FONT_SZ = self.edition.get("table_pt", 7)
        PAD_X = FONT_SZ / 7       # horizontal cell padding (mm)
        PAD_Y = FONT_SZ / 14      # vertical cell padding (mm)
        LINE_H = 3.2 * FONT_SZ / 7   # line height within cells (mm)

        # -- Measure column widths using actual font metrics -------------------
        self.set_font(FONT_BODY, "B", FONT_SZ)
        col_w = [0.0] * n_cols
        for row in all_rows:
            for i, cell in enumerate(row):
                if i < n_cols:
                    tw = self.get_string_width(_safe(cell)) + 2 * PAD_X
                    col_w[i] = max(col_w[i], tw)

        # Ensure every column has at least enough room for ~3 chars
        min_w = max(10, BODY_W / n_cols * 0.35)
        col_w = [max(min_w, min(w, BODY_W * 0.6)) for w in col_w]

        # Scale to fit exactly in BODY_W
        total = sum(col_w)
        if total > 0:
            scale = BODY_W / total
            col_w = [w * scale for w in col_w]
            # After scaling, enforce absolute minimum of 10mm
            for i in range(n_cols):
                if col_w[i] < 10:
                    col_w[i] = 10
            # Re-scale if minimums pushed us over
            total2 = sum(col_w)
            if total2 > BODY_W:
                scale2 = BODY_W / total2
                col_w = [w * scale2 for w in col_w]

        # -- Helper: compute exact row height via dry_run multi_cell ----------
        def _row_height(row, bold=False):
            self.set_font(FONT_BODY, "B" if bold else "", FONT_SZ)
            max_cell_h = LINE_H   # minimum one line
            for i in range(n_cols):
                text = _safe(row[i] if i < len(row) else "")
                cell_w = col_w[i] - 2 * PAD_X
                if cell_w <= 0:
                    continue
                result = self.multi_cell(
                    cell_w, LINE_H, text, align="L", dry_run=True,
                    output="HEIGHT",
                )
                max_cell_h = max(max_cell_h, result)
            return max_cell_h + 2 * PAD_Y

        # -- Helper: draw one row ----------------------------------------------
        def _draw_row(row, is_header=False, is_alt=False, bold=False):
            rh = _row_height(row, bold=is_header or bold)

            # Page break if row won't fit
            if self.get_y() + rh > PAGE_H - M_B:
                self.add_page()
                self.set_y(M_T + 4)   # gap below header zone
                if header and not is_header:
                    _draw_row(header, is_header=True)

            y0 = self.get_y()

            # Row background
            if is_header:
                self.set_fill_color(*C_TABLE_HDR)
            elif is_alt:
                self.set_fill_color(*C_TABLE_ALT)
            else:
                self.set_fill_color(255, 255, 255)
            self.rect(M_L, y0, BODY_W, rh, "F")

            # Disable auto page break while drawing cells — we handle
            # page breaks ourselves above.  multi_cell auto-break would
            # split a row across pages, leaving blank space and orphaned
            # background rects.
            self.set_auto_page_break(auto=False)

            # Cell text
            x = M_L
            for i in range(n_cols):
                text = _safe(row[i] if i < len(row) else "")
                w = col_w[i]

                if is_header:
                    self.set_font(FONT_BODY, "B", FONT_SZ)
                    self.set_text_color(*C_WHITE)
                else:
                    self.set_font(FONT_BODY, "B" if bold else "", FONT_SZ)
                    self.set_text_color(*C_BODY)
                # A cell holding only a fallback glyph (☐) leaves fpdf2 believing the page font is set: the next cell comes out garbled
                self.current_font_is_set_on_page = False

                self.set_xy(x + PAD_X, y0 + PAD_Y)
                self.multi_cell(w - 2 * PAD_X, LINE_H, text, align="L")
                x += w

            self.set_auto_page_break(auto=True, margin=M_B)

            # Horizontal rule under row
            self.set_draw_color(180, 180, 190)
            self.set_line_width(0.15)
            self.line(M_L, y0 + rh, M_L + BODY_W, y0 + rh)

            # Vertical column separators
            vx = M_L
            for i in range(n_cols + 1):
                self.line(vx, y0, vx, y0 + rh)
                if i < n_cols:
                    vx += col_w[i]

            self.set_y(y0 + rh)

        # -- Draw the table ----------------------------------------------------
        self.ln(2)
        # Ensure table doesn't start in the header zone
        if self.get_y() < M_T + 4:
            self.set_y(M_T + 4)

        if header:
            first = _row_height(rows[0]) if rows else 0
            if self.get_y() + _row_height(header, bold=True) + first > PAGE_H - M_B:
                self.add_page()
                self.set_y(M_T + 4)
            _draw_row(header, is_header=True)

        row_images = tdata.get("row_images", [])
        for ri, row in enumerate(rows):
            # If this row contains images, skip the table row and render
            # each image on its own page with the row text as caption.
            has_img = (ri < len(row_images)
                       and any(img for img in row_images[ri] if img))
            if has_img:
                # Build caption from non-image cells in this row
                caption_parts = [c for c in row if c.strip()]
                caption = " — ".join(caption_parts) if caption_parts else None
                for img_src in row_images[ri]:
                    if img_src:
                        self._render_image_page(img_src, caption=caption)
            else:
                _draw_row(row, is_alt=(ri % 2 == 1), bold=tdata["row_bold"][ri])

        self.ln(2)

    def _full_size_png(self, img_path):
        """Flatten an image to a temporary RGB PNG: (path to embed, aspect, temp file or None)."""
        import tempfile
        try:
            from PIL import Image as PILImage
            img = PILImage.open(img_path)
            aspect = img.size[0] / img.size[1]
            fd, tmp_path = tempfile.mkstemp(suffix=".png", prefix="tbs_img_")
            os.close(fd)
            _flatten(img).save(tmp_path, format="PNG")
            return tmp_path, aspect, tmp_path
        except Exception as e:
            print(f"  [warn] PIL error for {img_path}: {e}", file=sys.stderr)
            return img_path, 1.5, None

    def _render_image_page(self, img_path, caption=None):
        """Render an image INLINE in the text flow, capped to BODY_W x MAX_IMG_H so it does not
        dominate a page (was one dedicated full page per image, which ballooned the PDF). A page
        break happens only when the image + caption will not fit in the remaining content zone."""
        MAX_IMG_H = 118   # mm — cap so ~2 diagrams share a page; still readable
        _tmp_file = None
        if img_path in self.figures:
            w_px, h_px = _image_size(img_path)
            aspect = w_px / h_px
            embed_src = io.BytesIO(_print_image(img_path, min(BODY_W, MAX_IMG_H * aspect)))
        else:
            embed_src, aspect, _tmp_file = self._full_size_png(img_path)

        # Scale to fit BODY_W x MAX_IMG_H, preserving aspect.
        fit_w = BODY_W
        fit_h = fit_w / aspect
        if fit_h > MAX_IMG_H:
            fit_h = MAX_IMG_H
            fit_w = fit_h * aspect
        caption_pt = self.edition.get("table_pt", 7)
        caption_h = 6 if img_path not in self.figures else 16

        # Break to a new page if the figure + caption won't fit. Disable auto-break during placement
        # so fpdf never reflows the explicitly-positioned image, and clamp the top into the content
        # zone so it can't overlap the header rule.
        self.set_auto_page_break(auto=False)
        if self.get_y() + fit_h + caption_h > PAGE_H - M_B:
            self.add_page()
        x = M_L + (BODY_W - fit_w) / 2
        y = self.get_y() + 2
        if y < M_T + 2:
            y = M_T + 2
        self.image(embed_src, x=x, y=y, w=fit_w, h=fit_h)
        if _tmp_file and os.path.exists(_tmp_file):
            os.unlink(_tmp_file)
        self.set_y(y + fit_h + 1)
        self.set_auto_page_break(auto=True, margin=M_B)

        if not caption:
            caption = os.path.splitext(os.path.basename(img_path))[0]
        self.set_x(M_L)
        self.set_font(FONT_BODY, "I", caption_pt)
        self.set_text_color(*C_MUTED)
        self.multi_cell(BODY_W, 4, _safe(caption), align="C")
        self.ln(2)
        self.set_text_color(*C_BODY)


def _split_at_images(html):
    """
    Find standalone images — <p><img src="path"></p> — and split the HTML
    into a list of (text_segment, img_path_or_None) pairs, in document order.

    Each pair means: render text_segment first, then render img_path as a
    full-page figure.  The final pair always has img_path=None (trailing text).

    Any remaining <img> tags NOT wrapped in a solitary <p> are stripped
    (they would be inside tables, which already had their images stripped by
    _flatten_table_cells, but this catches any stragglers).
    """
    # Match <p [attrs]><img [any attrs including alt before src]></p>
    # markdown generates: <p><img alt="..." src="path" /></p>
    _STANDALONE = re.compile(
        r'<p[^>]*>\s*<img\b[^>]*\bsrc="([^"]+)"[^>]*/?\s*>\s*</p>',
        re.IGNORECASE | re.DOTALL,
    )

    result   = []
    last_end = 0

    for m in _STANDALONE.finditer(html):
        text_before = html[last_end : m.start()]
        result.append((text_before, None))
        result.append(("", m.group(1)))
        last_end = m.end()

    # Trailing text after last image
    remaining = html[last_end:]
    # Strip any stray <img> tags that weren't in standalone <p> wrappers
    remaining = re.sub(r'<img[^>]*/?>',  "", remaining, flags=re.IGNORECASE)
    result.append((remaining, None))

    # Also strip stray <img> from earlier text segments
    cleaned = []
    for text, img in result:
        if img is None:
            text = re.sub(r'<img[^>]*/?>',  "", text, flags=re.IGNORECASE)
        cleaned.append((text, img))

    return cleaned


def _build_tag_styles(body_pt=9, link_color=C_BODY):
    """Return tag_styles dict for write_html (uses fpdf2 FontFace API)."""
    from fpdf.fonts import FontFace, TextStyle
    from fpdf.html import DEFAULT_TAG_STYLES
    def ts(emphasis, size, color, font=None):
        return FontFace(
            family=font or FONT_BODY,
            emphasis=emphasis or None,
            size_pt=size,
            color=color,
        )
    def hts(emphasis, size, color, tag):
        # Heading with a REDUCED bottom margin (fpdf2 default b_margin=0.4 → 0.15) so the
        # blank space AFTER a heading title is minimal; keep fpdf2's default top margin.
        d = DEFAULT_TAG_STYLES[tag]
        return TextStyle(
            font_family=FONT_BODY, font_style=(emphasis or None),
            font_size_pt=size, color=color,
            t_margin=d.t_margin, l_margin=d.l_margin, b_margin=0.15,
        )
    # code/pre: monospace so code/config reads as FIXED-WIDTH (the styling the reports need).
    code_font = FONT_MONO   # "Mono" (Andale Mono / Monaco / DejaVu Mono) or Courier (ASCII fallback)
    return {
        "h1": hts("B",  15 + body_pt - 9, C_ACCENT, "h1"),
        "h2": hts("B",  13 + body_pt - 9, C_DARK,   "h2"),
        "h3": hts("B",  11 + body_pt - 9, C_DARK,   "h3"),
        "h4": hts("BI", 10 + body_pt - 9, C_DARK,   "h4"),
        "h5": hts("BI",  9, C_DARK,   "h5"),
        "h6": hts("I",   9, C_MUTED,  "h6"),
        "code": FontFace(
            family=code_font, size_pt=8, color=C_BODY,
            fill_color=(230, 230, 235),
        ),
        "pre": FontFace(
            family=code_font, size_pt=7, color=C_BODY,
            fill_color=(235, 235, 240),
        ),
        "ol":         ts("",   body_pt, C_BODY),
        "ul":         ts("",   body_pt, C_BODY),
        "li":         ts("",   body_pt, C_BODY),
        "p":          ts("",   body_pt, C_BODY),
        "blockquote": ts("",   body_pt, C_BODY),
        "a":          ts("",   body_pt, link_color),
        "em":         ts("I",  body_pt, C_BODY),
        "strong":     ts("B",  body_pt, C_BODY),
    }


# -- Main ----------------------------------------------------------------------

def build_pdf(cfg, pages, toc_pages=()):
    pdf = BrochurePDF()
    pdf.edition = cfg
    pdf.toc_pages = list(toc_pages)

    print("Building cover page...")
    pdf.cover_page(pages)

    print("Building table of contents...")
    pdf.toc_page(pages)

    if cfg["teacher_page"]:
        print("Building 'For Teachers' summary page...")
        pdf.teacher_summary_page()

    prev_section = None
    for i, page in enumerate(pages, start=1):
        src     = page["src"]
        title   = page["title"]
        section = page["section"]
        basename = os.path.basename(src)

        page_before = pdf.page_no()

        if section and section != prev_section:
            pdf.section_break(section)
        prev_section = section

        if "text" in page:
            html_body = rewrite_image_srcs(site_links(md_text_to_html(page["text"])))
            # One paragraph per bullet: the shared <br> list layout sets wrapped lines too tight at this body size.
            html_body = re.sub(r"<li>(.*?)</li>", r"<p>•  \1</p>", html_body, flags=re.DOTALL)
            html_body = re.sub(r"</?ul>", "", html_body)
            pdf.figures.update(figure_info(html_body))
        else:
            html_body = rewrite_image_srcs(md_to_html(src))
            # Strip first h1 — already rendered by chapter_header
            html_body = re.sub(r'<h1[^>]*>.*?</h1>\s*', '', html_body,
                               count=1, flags=re.DOTALL)

        pdf.chapter_header(i, title, section)
        pdf.chapter_body(html_body)
        pdf.flush_floats()

        print(f"  [{i:2d}/{len(pages)}] {title}  ({basename})  "
              f"pp {page_before+1}-{pdf.page_no()}")
    return pdf


def main():
    ap = argparse.ArgumentParser(description="Build a TBS brochure PDF.")
    ap.add_argument("--edition", choices=sorted(EDITIONS), default="tbs001",
                    help="tbs001 = full engineering prospectus (default); "
                         "tbs002 = standalone classroom brochure; "
                         "proposal = page-limited summary for funding applications")
    args = ap.parse_args()
    cfg = EDITIONS[args.edition]
    # Generated brochures are build artifacts — write them into published/assets/ (gitignored),
    # not the repo root. The TBS-002 booklet and the proposal edition are served from there; publish.sh keeps the big
    # TBS-001 prospectus out of the deployed site (generated after the build, stale copy cleared
    # before it) so it stays a local-only artifact.
    out_dir = os.path.join(PROJECT_ROOT, "published", "assets")
    os.makedirs(out_dir, exist_ok=True)
    output_pdf = os.path.join(out_dir, cfg["output"])

    if cfg["source"] == "chapters":
        pages = proposal_chapters(os.path.join(PROJECT_ROOT, cfg["src"]))
    elif cfg["source"] == "nav":
        print(f"Parsing navigation from {MKDOCS_YML}...")
        pages = parse_nav(MKDOCS_YML, cfg.get("exclude", frozenset()))
    else:
        pages = [{"title": p["title"],
                  "src": os.path.join(PROJECT_ROOT, p["src"]),
                  "section": p["section"]} for p in cfg["pages"]]
    print(f"  {len(pages)} unique pages found ({args.edition})")

    pdf = build_pdf(cfg, pages)
    if cfg["source"] == "chapters":
        pdf = build_pdf(cfg, pages, toc_pages=pdf.toc_log)     # second pass: page numbers in the contents
        if pdf.page_no() > cfg["max_pages"]:
            sys.exit(f"ERROR: {pdf.page_no()} pages; the {args.edition} edition is limited to {cfg['max_pages']}")

    print(f"\nWriting {output_pdf}...")
    pdf.output(output_pdf)

    size_mb = os.path.getsize(output_pdf) / 1_048_576
    if size_mb > cfg.get("max_mb", float("inf")):
        os.unlink(output_pdf)
        sys.exit(f"ERROR: {size_mb:.1f} MB; the {args.edition} edition is limited to {cfg['max_mb']} MB")
    print(f"Done. {pdf.page_no()} pages, {size_mb:.1f} MB -> {output_pdf}")


if __name__ == "__main__":
    main()
