#!/usr/bin/env python3
"""Scan HTML/text files for copy problems. Usage:
check_copy.py [--no-dashes] [--no-hyphens] [--banned words.txt] FILE_OR_DIR ...
Checks: em/en dashes, spaced hyphens, hyphenated words (optional), stock phrases,
sentences over 32 words, missing <title> or not exactly one <h1> (HTML)."""
import sys, re, pathlib, html
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import read_text_any  # noqa: E402
STOCK = ["seamless","robust","leverage","comprehensive","tailored","journey","peace of mind",
         "navigate","empower","landscape","ensure","cutting-edge","cutting edge","game-changer","unlock"]
def text_of(raw):
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
def main(a):
    nod = "--no-dashes" in a or True
    noh = "--no-hyphens" in a
    banned = list(STOCK)
    if "--banned" in a:
        i = a.index("--banned"); banned += [l.strip().lower() for l in read_text_any(a[i+1]).splitlines() if l.strip()]; del a[i:i+2]
    paths = []
    for p in [x for x in a if not x.startswith("--")]:
        p = pathlib.Path(p)
        paths += [q for q in p.rglob("*") if q.suffix in (".html",".md",".txt")] if p.is_dir() else [p]
    bad = 0
    for p in paths:
        raw = read_text_any(p); t = text_of(raw); out = []
        if re.search("[—–]", t): out.append("em/en dash")
        if re.search(r"\s-\s", t): out.append("spaced hyphen")
        if noh and re.search(r"\b[A-Za-z]+-[A-Za-z]+\b", t): out.append("hyphenated word")
        for w in banned:
            if re.search(r"\b"+re.escape(w)+r"\b", t, re.I): out.append("stock phrase: "+w)
        for s in re.split(r"(?<=[.!?])\s+", t):
            if len(s.split()) > 32: out.append("long sentence: "+" ".join(s.split()[:8])+"..."); break
        if p.suffix == ".html":
            if not re.search(r"(?i)<title>.+</title>", raw): out.append("missing title")
            if len(re.findall(r"(?i)<h1[\s>]", raw)) != 1: out.append("h1 count != 1")
        if out: bad += 1; print(p, "->", "; ".join(out))
    print(f"{len(paths)} files, {bad} with issues"); return 1 if bad else 0
sys.exit(main(sys.argv[1:]))
