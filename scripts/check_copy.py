#!/usr/bin/env python3
"""Scan HTML/text files for copy problems. Usage:
check_copy.py [--style style.json] [--no-dashes] [--no-hyphens] [--banned words.txt]
              [--claims] [--unicode] [--phrases] [--fix] [--readability] [--industry NAME] FILE_OR_DIR ...

Always on: stock buzzwords, sentences over 32 words, missing <title> or not exactly one <h1> (HTML).
Per client (off unless the client's style file or a flag turns them on):
  dashes        em/en dashes and spaced hyphens   (style "no_dashes": true, or --no-dashes)
  hyphens       hyphenated words                   (style "no_hyphens": true, or --no-hyphens)
  heading case  "title" or "sentence" for h1 to h3 (style "heading_case")
  banned words  the client's own list              (style "banned": [...], or --banned FILE, one per line)
House style is the client's choice, not a universal rule. Start from templates/style-rules.example.json.

Extra checks (off unless asked for):
  --claims       statistics, dollar amounts, "according to" and superlatives with no source or external link
                 in the same paragraph. It cannot tell whether a source is real or says what you say: check it.
  --unicode      invisible or odd characters (zero-width, direction marks, exotic spaces, tag characters).
                 Joiners and variation selectors that belong to emoji or to scripts that need them are kept.
  --phrases      stock AI phrasings from a fixed list, with the plain swap for each. Nothing else is reworded.
  --fix          write the changes back to the files (cleans characters; with --phrases also swaps the listed
                 phrases, never inside tags, code, scripts or links). Back the files up first.
  --readability  approximate Flesch Reading Ease, Flesch-Kincaid grade and sentence length, with a school year
                 guide for --industry (trades, hospitality, legal, finance, engineering, ...). A guide, not a
                 target, and it never changes the exit code. Syllables are estimated by rule, so scores differ
                 a little from tools that use a dictionary.

Claim patterns, phrase swaps and character lists are adapted from claude-seo (AgriciDaniel, MIT).
The two Flesch formulas are the published ones, as used by textstat (MIT)."""
import sys, re, json, pathlib, html, unicodedata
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


# ---------------- paragraphs ----------------
LINK = "\x01"
BLOCK = r"address|article|aside|blockquote|br|dd|div|dl|dt|figcaption|figure|footer|h[1-6]|header|hr|li|main|nav|ol|p|section|table|td|th|tr|ul|body|html|form|button"


def blocks(raw, suffix, prose_only=False):
    """Paragraph-sized pieces of visible text. External links and markdown links leave a marker behind.
    prose_only (readability) uses <main> when present and drops navigation, header, footer and forms."""
    if suffix in (".html", ".htm"):
        raw = re.sub(r"(?is)<!--.*?-->|<(script|style|noscript|template|head|title|svg)\b.*?</\1>", " ", raw)
        if prose_only:
            m = re.search(r"(?is)<main\b[^>]*>(.*?)</main>", raw)
            raw = m.group(1) if m else raw
            raw = re.sub(r"(?is)<(nav|header|footer|aside|form)\b.*?</\1>", "\n\n", raw)
        raw = re.sub(r"(?is)<a\b[^>]*?href\s*=\s*[\"']https?://[^>]*>", LINK, raw)
        raw = re.sub(rf"(?i)</?(?:{BLOCK})\b[^>]*>", "\n\n", raw)
        raw = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    else:
        raw = re.sub(r"(?s)```.*?```", "\n\n", raw)
        raw = re.sub(r"\[([^\]\n]*)\]\(https?://[^)\s]*\)", LINK + r"\1", raw)
        raw = re.sub(r"\[([^\]\n]*)\]\([^)]*\)", r"\1", raw)
        raw = re.sub(r"(?m)^\s*(?:#{1,6}|[-*+]|\d+\.|>)\s+", "\n\n", raw)
        raw = re.sub(r"(?m)^\s*\|.*$", lambda m: "\n\n" + m.group(0), raw)
    return [" ".join(b.split()) for b in re.split(r"\n\s*\n", raw) if b.strip()]


# ---------------- claims ----------------
CLAIMS = [
    ("statistic", r"\b\d+(?:\.\d+)?\s*(?:%|per\s?cent\b)"),
    ("dollar amount", r"(?:A|AU)?\$\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:k|m|bn|million|billion)\b)?"),
    ("quantity", r"\b\d{1,3}(?:,\d{3})+\+?\s+[A-Za-z]+|\b\d+(?:\.\d+)?\s*(?:million|billion)\b|\b(?:over|more than)\s+\d+\s+(?:customers|clients|businesses|homes|jobs|projects|reviews|years)\b"),
    ("comparative", r"\b\d+(?:\.\d+)?\s*(?:x|times)\s+(?:more|less|faster|slower|higher|lower|better|cheaper)\b|\b(?:twice|half)\s+as\s+\w+"),
    ("authority", r"\baccording\s+to\b|\b(?:studies|research|surveys|statistics|experts)\s+(?:show|shows|say|says|found|suggest|suggests)\b"),
    ("superlative", r"\bthe\s+best\b|\bbest\s+in\b|\bnumber\s+one\b|\bno\.\s?1\b|(?<![\w&])#1\b|\bleading\b(?!\s+to\b)|\bcheapest\b|\blowest\s+prices?\b|\bfastest\b|\bmost\s+(?:trusted|popular|experienced|affordable|reliable|recommended)\b|\btop[- ]rated\b|\blargest\b|\bbiggest\b|\baward[- ]winning\b|\bunbeatable\b"),
]
SOURCED = re.compile(LINK + r"|https?://|\[\^?\d+\]|(?i:\bsource\s*:)")


def find_claims(raw, suffix):
    """(kind, matched text, short context) for every claim in a paragraph with no source marker."""
    bl = blocks(raw, suffix)
    out = []
    for i, b in enumerate(bl):
        after = bl[i + 1] if i + 1 < len(bl) else ""
        if SOURCED.search(b) or re.match(r"(?i)\W*sources?\s*:", after):
            continue
        spans = []
        for kind, rx in CLAIMS:
            for m in re.finditer(rx, b, re.I):
                if not any(m.start() < e and s < m.end() for s, e in spans):
                    spans.append((m.start(), m.end()))
                    out.append((kind, m.group(0).strip(), b[max(0, m.start() - 30):m.end() + 30]))
    return out


# ---------------- invisible characters ----------------
DELETE = {0x00AD: "soft hyphen", 0x180E: "mongolian vowel separator", 0x200B: "zero-width space", 0x200E: "left-to-right mark",
          0x200F: "right-to-left mark", 0x202A: "direction embedding", 0x202B: "direction embedding", 0x202C: "direction pop",
          0x202D: "direction override", 0x202E: "direction override", 0x2060: "word joiner", 0x2061: "invisible operator",
          0x2062: "invisible operator", 0x2063: "invisible operator", 0x2064: "invisible operator", 0x2066: "direction isolate",
          0x2067: "direction isolate", 0x2068: "direction isolate", 0x2069: "direction isolate", 0x3164: "hangul filler",
          0xFEFF: "zero-width no-break space", 0xFFA0: "halfwidth hangul filler"}
SPACES = dict({c: " " for c in [0x00A0, 0x202F, 0x205F] + list(range(0x2000, 0x200B))}, **{})
SPACES.update({0x2028: "\n", 0x2029: "\n\n"})
GLUE = {0x200C: "zero-width non-joiner", 0x200D: "zero-width joiner", 0xFE0E: "variation selector", 0xFE0F: "variation selector"}


def _emojiish(ch):
    if not ch:
        return False
    c = ord(ch)
    return unicodedata.category(ch) == "So" or 0x1F000 <= c <= 0x1FAFF or 0x2600 <= c <= 0x27BF or c in (0x203C, 0x2049, 0x20E3, 0x2139) or 0x2194 <= c <= 0x21AA


def clean_unicode(text):
    """Return (cleaned text, {label: count})."""
    out, found, in_flag = [], {}, False
    for i, ch in enumerate(text):
        c = ord(ch)
        prev, nxt = (text[i - 1] if i else ""), (text[i + 1] if i + 1 < len(text) else "")
        if 0xE0000 <= c <= 0xE007F:
            if in_flag:  # subdivision flags are U+1F3F4 followed by tag characters
                out.append(ch); in_flag = c != 0xE007F; continue
            label = "unicode tag character"
        else:
            in_flag = c == 0x1F3F4
            if c in DELETE:
                label = DELETE[c]
            elif c in SPACES:
                label = "exotic space"; out.append(SPACES[c])
            elif c in GLUE:
                letter = c in (0x200C, 0x200D) and any(x and x > "\x7f" and unicodedata.category(x)[0] in "LM" for x in (prev, nxt))
                keycap = c in (0xFE0E, 0xFE0F) and prev and prev in "0123456789#*" and nxt == "\u20e3"
                if letter or keycap or _emojiish(prev) or _emojiish(nxt):
                    out.append(ch); continue
                label = GLUE[c]
            else:
                out.append(ch); continue
        found[label] = found.get(label, 0) + 1
    return "".join(out), found


# ---------------- listed phrases ----------------
AP = "['\u2019]"
PHRASES = [(r"delve\s+deeper\s+into", "explore"), (r"delve\s+into", "explore"), (r"ever-(?:evolving|changing)", "changing"),
           (r"navigating\s+the\s+complexities\s+of", "handling"), (r"embark\s+on\s+a\s+journey", "begin"),
           (r"a\s+testament\s+to", "evidence of"), (r"by\s+leveraging", "by using"),
           (r"(?:leverage|harness)\s+the\s+power\s+of", "use"), (r"(?:leveraging|harnessing)\s+the\s+power\s+of", "using"),
           (r"elevate\s+your", "improve your"), (r"cutting[- ]edge", "modern"), (r"state-of-the-art", "modern"),
           (rf"in\s+today{AP}s\s+(?:fast-paced|digital|competitive)\s+(?:world|age|landscape)", "today"),
           (r"when\s+it\s+comes\s+to", "for"), (r"first\s+and\s+foremost", "first"), (r"last\s+but\s+not\s+least", "finally")]
PHRASES = [(re.compile(r"\b" + p + r"\b", re.I), r) for p, r in PHRASES]


def _swap(segment, changes):
    for rx, new in PHRASES:
        def repl(m):
            r = new[0].upper() + new[1:] if m.group(0)[0].isupper() else new
            changes.append((m.group(0), r))
            return r
        segment = rx.sub(repl, segment)
    return segment


def swap_phrases(raw, suffix):
    """Swap only the listed phrases, only in running text. Returns (new text, [(from, to)])."""
    if suffix in (".html", ".htm"):
        keep = r"(?is)(<(?:script|style|pre|code)\b.*?</(?:script|style|pre|code)>|<!--.*?-->|<[^>]*>)"
    else:
        keep = r"(?s)(```.*?```|`[^`\n]*`|\]\([^)]*\)|https?://\S+|<[^>]*>)"
    changes = []
    parts = re.split(keep, raw)
    for i in range(0, len(parts), 2):
        parts[i] = _swap(parts[i], changes)
    return "".join(parts), changes


# ---------------- readability ----------------
YEARS = {"trades": (7, 9), "construction": (7, 9), "hospitality": (7, 9), "retail": (7, 9), "health": (7, 9), "general": (7, 9),
         "legal": (7, 12), "finance": (7, 12), "accounting": (7, 12), "engineering": (7, 12)}


def syllables(word):
    """Estimate syllables: count vowel groups after dropping silent endings."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if len(w) <= 3:
        return 1
    if re.search(r"[^aeiouytd]ed$", w):
        w = w[:-2]
    elif w.endswith("es") and not re.search(r"(?:[sxzcg]|ch|sh)es$|[^aeiouy]les$", w):
        w = w[:-2]
    elif w.endswith("e") and not re.search(r"[^aeiouy]le$|ee$|ye$|oe$", w):
        w = w[:-1]
    return max(1, len(re.findall(r"[aeiouy]+", w)))


def readability(raw, suffix):
    """Dict of approximate scores, or None when there is no prose to score."""
    nsent = nword = nsyl = 0
    for b in blocks(raw, suffix, prose_only=True):
        b = b.replace(LINK, "")
        words = re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", b)
        if not words or (len(words) < 4 and not re.search(r"[.!?]", b)):
            continue  # headings, buttons and labels are not sentences
        nsent += max(1, len([s for s in re.split(r"[.!?]+(?=\s|$)", b) if re.search("[A-Za-z]", s)]))
        nword += len(words)
        nsyl += sum(syllables(w) for w in words)
    if not nword:
        return None
    wps, spw = nword / nsent, nsyl / nword
    return {"words": nword, "sentences": nsent, "syllables": nsyl, "words_per_sentence": round(wps, 1),
            "reading_ease": round(206.835 - 1.015 * wps - 84.6 * spw, 1), "grade": round(0.39 * wps + 11.8 * spw - 15.59, 1)}


def take(a, name):
    if name not in a:
        return None
    i = a.index(name)
    if i + 1 >= len(a):
        sys.exit(f"{name} needs a value")
    v = a[i + 1]; del a[i:i + 2]
    return v


def flag(a, name):
    found = name in a
    while name in a:
        a.remove(name)
    return found


def main(a):
    style = {}
    sp = take(a, "--style")
    if sp: style = load_style(sp)
    industry = (take(a, "--industry") or "general").lower()
    if industry not in YEARS:
        sys.exit("--industry must be one of: " + ", ".join(sorted(YEARS)))
    bp = take(a, "--banned")
    claims, uni, phr, fix, read = (flag(a, f) for f in ("--claims", "--unicode", "--phrases", "--fix", "--readability"))
    uni = uni or fix
    nod = flag(a, "--no-dashes") or bool(style.get("no_dashes"))
    noh = flag(a, "--no-hyphens") or bool(style.get("no_hyphens"))
    case = style.get("heading_case")
    stock = list(STOCK) if style.get("stock_phrases", True) else []
    banned = [w.strip().lower() for w in style.get("banned", []) if w.strip()]
    if bp: banned += [l.strip().lower() for l in read_text_any(bp).splitlines() if l.strip()]
    unknown = [x for x in a if x.startswith("--")]
    if unknown:
        sys.exit("unknown option: " + " ".join(unknown))
    paths = []
    for p in a:
        p = pathlib.Path(p)
        paths += [q for q in p.rglob("*") if q.suffix in (".html", ".md", ".txt")] if p.is_dir() else [p]
    bad = fixed = 0
    for p in paths:
        raw = read_text_any(p); out = []; notes = []
        suffix = p.suffix.lower()
        if uni or phr:
            new, found = clean_unicode(raw) if uni else (raw, {})
            new2, changes = swap_phrases(new, suffix) if phr else (new, [])
            swaps = sorted({f"'{x}' -> '{y}'" for x, y in changes})
            if fix and new2 != raw:
                if "\ufffd" in raw:
                    out.append("not fixed: the file is not valid UTF-8, convert it first")
                else:
                    p.write_bytes(new2.encode("utf-8")); fixed += 1; raw = new2
                    notes.append("fixed: " + "; ".join([f"{k} x{n}" for k, n in sorted(found.items())] + swaps))
                    found, swaps = {}, []
            if found: out.append("invisible characters: " + ", ".join(f"{k} x{n}" for k, n in sorted(found.items())))
            if swaps: out.append("listed phrase: " + ", ".join(swaps))
        t = text_of(raw)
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
        if claims:
            for kind, what, ctx in find_claims(raw, suffix):
                out.append(f"claim without source ({kind}): '{what}' in \"{ctx.replace(LINK, '').strip()}\"")
        for n in notes:
            print(p, "->", n)
        if out: bad += 1; print(p, "->", "; ".join(out))
        if read:
            r = readability(raw, suffix)
            if r is None:
                print(p, "-> readability: no prose to score")
            else:
                lo, hi = YEARS[industry]
                note = "above the guide" if r["grade"] > hi + 0.5 else "within or below the guide"
                print(p, f"-> readability (approximate): reading ease {r['reading_ease']}, grade {r['grade']}, "
                         f"{r['words_per_sentence']} words a sentence; guide for {industry}: Year {lo} to {hi}, {note}")
    print(f"{len(paths)} files, {bad} with issues" + (f", {fixed} fixed" if fix else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
