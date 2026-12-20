#!/usr/bin/env python3
"""Scan HTML/text files for copy problems. Usage:
check_copy.py [--style style.json] [--no-dashes] [--no-hyphens] [--banned words.txt] FILE_OR_DIR ...

Always on: stock buzzwords, sentences over 32 words, missing <title> or not exactly one <h1> (HTML).
Per client (off unless the client's style file or a flag turns them on):
  dashes        em/en dashes and spaced hyphens   (style "no_dashes": true, or --no-dashes)
  hyphens       hyphenated words                   (style "no_hyphens": true, or --no-hyphens)
  heading case  "title" or "sentence" for h1 to h3 (style "heading_case")
  banned words  the client's own list              (style "banned": [...], or --banned FILE, one per line)
House style is the client's choice, not a universal rule. Start from templates/style-rules.example.json."""
import sys, re, json, pathlib, html
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import read_text_any  # noqa: E402

STOCK = ["seamless", "robust", "leverage", "comprehensive", "tailored", "journey", "peace of mind",
         "navigate", "empower", "landscape", "ensure", "cutting-edge", "cutting edge", "game-changer", "unlock"]
SMALL = set("a an and as at but by for from in into of on or nor per the to vs via with up off out over".split())


def text_of(raw):
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))


def headings(raw):
    return [" ".join(html.unescape(re.sub(r"(?s)<[^>]+>", " ", h)).split())
            for h in re.findall(r"(?is)<h[1-3][^>]*>(.*?)</h[1-3]>", raw)]


def case_problem(h, mode):
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z']*", h)]
    if not words:
        return False
    rest = words[1:]
    if mode == "title":
        return words[0][0].islower() or any(w[0].islower() and w.lower() not in SMALL for w in rest)
    if mode == "sentence":
        # Proper nouns are fine; flag only when most later words are capitalised, which reads as Title Case.
        long_rest = [w for w in rest if len(w) > 3]
        return words[0][0].islower() or (len(long_rest) >= 2 and sum(w[0].isupper() for w in long_rest) > len(long_rest) / 2)
    return False


def load_style(path):
    s = json.loads(read_text_any(path))
    mode = s.get("heading_case")
    if mode not in (None, "title", "sentence"):
        sys.exit(f"style file: heading_case must be \"title\", \"sentence\" or null, not {mode!r}")
    return s


def main(a):
    style = {}
    if "--style" in a:
        i = a.index("--style"); style = load_style(a[i + 1]); del a[i:i + 2]
    nod = "--no-dashes" in a or bool(style.get("no_dashes"))
    noh = "--no-hyphens" in a or bool(style.get("no_hyphens"))
    case = style.get("heading_case")
    stock = list(STOCK) if style.get("stock_phrases", True) else []
    banned = [w.strip().lower() for w in style.get("banned", []) if w.strip()]
    if "--banned" in a:
        i = a.index("--banned"); banned += [l.strip().lower() for l in read_text_any(a[i + 1]).splitlines() if l.strip()]; del a[i:i + 2]
    paths = []
    for p in [x for x in a if not x.startswith("--")]:
        p = pathlib.Path(p)
        paths += [q for q in p.rglob("*") if q.suffix in (".html", ".md", ".txt")] if p.is_dir() else [p]
    bad = 0
    for p in paths:
        raw = read_text_any(p); t = text_of(raw); out = []
        if nod and re.search("[\u2014\u2013]", t): out.append("em/en dash")
        if nod and re.search(r"\s-\s", t): out.append("spaced hyphen")
        if noh and re.search(r"\b[A-Za-z]+-[A-Za-z]+\b", t): out.append("hyphenated word")
        for w in stock:
            if re.search(r"\b" + re.escape(w) + r"\b", t, re.I): out.append("stock phrase: " + w)
        for w in banned:
            if re.search(r"\b" + re.escape(w) + r"\b", t, re.I): out.append("banned word: " + w)
        for s in re.split(r"(?<=[.!?])\s+", t):
            if len(s.split()) > 32: out.append("long sentence: " + " ".join(s.split()[:8]) + "..."); break
        if p.suffix == ".html":
            if not re.search(r"(?i)<title>.+</title>", raw): out.append("missing title")
            if len(re.findall(r"(?i)<h1[\s>]", raw)) != 1: out.append("h1 count != 1")
            if case:
                for h in headings(raw):
                    if case_problem(h, case): out.append(f"heading not {case} case: {h[:60]}")
        if out: bad += 1; print(p, "->", "; ".join(out))
    print(f"{len(paths)} files, {bad} with issues"); return 1 if bad else 0


sys.exit(main(sys.argv[1:]))
