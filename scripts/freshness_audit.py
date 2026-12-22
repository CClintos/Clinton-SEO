#!/usr/bin/env python3
"""Find dates that mislead readers and important pages that have gone stale. Read-only. Usage:
freshness_audit.py URL_OR_FILE... [--sitemap URL_OR_FILE] [--history DIR] [--gsc EXPORT]
                   [--archive-pattern REGEX] [--today YYYY-MM-DD] [--out CSV]
                   [--check-links] [--max 200] [--delay 0.5] [--allow-unclosed]

F1 date moved but the main text did not (needs --history from seo_diff.py snap --history)
F2 visible date, JSON-LD dateModified and sitemap lastmod disagree, or modified is before published
F3 published or modified date in the future          F4 old year on a page meant to be current
F5 most pages share one modified date                F6 broken source links (--check-links) or article with no author
F7 unchanged for 12 months, position 4 to 12 and high impressions (needs --history and --gsc)

With no URL_OR_FILE, every URL in --sitemap is audited. With targets, the sitemap only supplies lastmod dates.
News, blog posts, dated posts, case studies and --archive-pattern matches are archives: F4 and F7 skip them.
Dates are read day first (Australian). Nothing on the site is changed and nothing is fetched for local files,
except the sources a page links to when you add --check-links (only 404 and 410 count as broken).
Exit 0 no findings, 1 findings, 2 nothing could be read or bad options."""
import sys, os, re, time, argparse, csv, datetime, collections, urllib.parse, pathlib, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import parse, fetch_bytes, decode_bytes, read_text_any, norm_host
from _gsc import load, GscError
import seo_diff
import sitemap_check

# Our own heuristics, not Google rules.
SAME_TEXT, GAP_DAYS, SHARED, SHARED_MIN, STALE_DAYS, MIN_WORDS = 0.98, 7, 0.8, 10, 365, 50
HEURISTICS = ("The 98% same-text, 7-day, 80% (of at least 10 pages) and 12-month figures are our own heuristics, not Google rules. "
              "So is 'high impressions' (top quarter of pages in the export).")
MISLEADS = "misleads readers; rater guidelines rate fake dates Low or Lowest"
FIX = "Make a real update to the page, or remove the claim."
LOCAL = ("127.0.0.1", "localhost", "::1")
SOCIAL = re.compile(r"(^|\.)(facebook|twitter|x|linkedin|instagram|youtube|youtu|tiktok|pinterest|whatsapp|wa|reddit|t|goo|bit)\.(com|be|me|co|gl|ly)$")

ARCHIVE_PATH = re.compile(r"/(news|blog|posts?|archive[sd]?|case[-_]stud(y|ies)|press|media[-_]releases?|events?|announcements?)(?=[/._-]|$)"
                          r"|/(19|20)\d\d/(\d\d/)?|(19|20)\d\d-\d\d-\d\d", re.I)
ARCHIVE_TYPES = {"NewsArticle", "BlogPosting", "Event", "LiveBlogPosting"}
ARCHIVE_TEXT = re.compile(r"\bcase stud(y|ies)\b|\bannual report\b|\bmeeting minutes\b", re.I)
ARCHIVE_NOTICE = re.compile(r"\b(is|has been) (archived|no longer (being )?(updated|maintained|current))\b|\barchived (page|article|content)\b", re.I)

_YEAR = r"(?P<year>(?:19|20)\d\d(?:\s?[-/\u2013]\s?(?:\d\d)?\d\d)?)"
_THING = r"(?:guide|guides|prices|pricing|price list|rates|costs|fees|checklist|edition)"
# "2024 guide", "2024 price guide", "prices for 2025", "guide to X prices in 2024"
PAST = re.compile(r"\b(was|were|had|rose|fell|increased|decreased|introduced|changed|moved|launched|began|started|dropped|saw)\b", re.I)
STALE = [re.compile(r"(?<![\w$.,:/+-])(?<!\d )" + _YEAR + r"(?:\s+[A-Za-z][\w-]*){0,2}?\s+" + _THING + r"\b", re.I),
         re.compile(r"\b" + _THING + r"\s+(?:for|in)\s+" + _YEAR + r"(?![\w.,]?\d)", re.I)]
# a bare year in a title or H1 needs "for" or "in" before it, or a price or guide word nearby: 2020 may be a postcode
TITLE_YEAR = re.compile(r"(?<![\w$.,:/+-])(?<!\d )" + _YEAR + r"(?![\w]|[.,:]\d| \d)")
CURRENT_WORD = re.compile(r"\b(guide|prices?|pricing|rates|costs?|fees|checklist|best|top|tips|edition|update|rules|trends|changes|deals)\b", re.I)
NOT_CURRENCY = re.compile(r"(?:\b(since|from|until|before|after|during|compared (?:with|to)|versus|vs\.?|established|est\.?|founded|copyright|"
                          r"act|regulations?|code|award(?:s|ed)?|winners?|finalists?|server|windows|office|exchange|sql|studio|word|excel|"
                          r"outlook|access|project|visio|revit|autocad|sharepoint|history|review of|nsw|vic|qld|tas|sa|wa|nt)|©|\(c\))\W*(?:the\s+|our\s+|in\s+)?$", re.I)
LEGAL_AFTER = re.compile(r"^\W*(?:\(\w+\)\W*)?(act|regulations?|awards?|winners?|finalists?|census|olympics)\b", re.I)
# "our 2000 litre tank guide" is a size, not a year
UNIT_AFTER = re.compile(r"^[\s-]*(litres?|l|points?|sq|square|metres?|m|mm|kg|watts?|w|series|rpm|psi|words?|steps?)\b", re.I)
AWARD = re.compile(r"\b(awards?|winners?|finalists?)\b(?![\s-]*winning)", re.I)


def end_year(text):
    """'2025-26' ends in 2026."""
    parts = re.findall(r"\d+", text)
    y = int(parts[0])
    if len(parts) > 1:
        y2 = int(parts[1]) if len(parts[1]) == 4 else y // 100 * 100 + int(parts[1])
        return y2 if y2 == y + 1 else y
    return y


def stale_years(text, today, patterns, history_ok=False):
    """Phrases naming a past year as if it were current, one sentence at a time."""
    out = []
    for sentence in re.split(r"(?<=[.!?])(?<!\b[Ee]st\.)(?<!\bvs\.)\s+|\n", text):
        years = [end_year(m) for m in re.findall(r"(?<![$\d.,])\b(20\d\d(?:\s?[-/\u2013]\s?(?:20)?\d\d)?)\b", sentence)]
        if any(y >= today.year for y in years):
            continue            # the sentence also names this year or later: a comparison or a range
        if history_ok and PAST.search(sentence):
            continue            # telling what happened then, not offering it as current
        for rx in patterns:
            for m in rx.finditer(sentence):
                y = end_year(m["year"])
                start = m.start("year")
                if UNIT_AFTER.search(sentence[m.end("year"):]) or (rx is TITLE_YEAR and AWARD.search(sentence)):
                    continue
                if rx is TITLE_YEAR and not (CURRENT_WORD.search(sentence) or re.search(r"\b(for|in)\s+$", sentence[:start], re.I)):
                    continue
                if 2000 <= y < today.year and not NOT_CURRENCY.search(sentence[:start]) and not LEGAL_AFTER.search(sentence[m.end("year"):]):
                    out.append(" ".join(sentence[max(0, m.start() - 20):m.end() + 20].split()))
    return list(dict.fromkeys(out))


class Doc:
    def __init__(self, target, st, fin, hdr, body, today):
        self.target = target
        self.page = parse(body)
        self.content = seo_diff.content_of(body)
        self.snap = seo_diff.snapshot_of(st, fin, hdr, body)
        self.nodes, self.ld_broken = seo_diff.ld_nodes(self.page.jsonld)
        self.base = fin if str(fin).startswith("http") else ""
        canon = self.page.canonical if self.page.canonical.startswith("http") else ""
        self.url = self.base or canon
        self.sitemap = ""
        # (source, kind) -> [(written, readings)]
        self.dates = collections.defaultdict(list)
        for src, found in (("JSON-LD", seo_diff.ld_dates(self.nodes)), ("visible", seo_diff.visible_dates(self.content))):
            for kind, text in found:
                r = seo_diff.parse_date(text)
                if r:
                    self.dates[src, kind].append((text, r))
        self.today = today
        self.marked_author = bool(re.search(r"""itemprop\s*=\s*["']author""", body, re.I))

    def one(self, src, kind):
        """The single date of this source and kind, or None when there is none or several differ (a listing page)."""
        found = self.dates.get((src, kind), [])
        return found[0] if len({tuple(r) for _, r in found}) == 1 else None

    def types(self):
        return {t for n in self.nodes for t in seo_diff.types_of(n)}

    def is_archive(self, pattern):
        path = urllib.parse.urlsplit(self.url).path if self.url else "/" + pathlib.PurePath(self.target).as_posix()
        head = " ".join([self.page.title, *self.page.h1])
        return bool(ARCHIVE_PATH.search(path) or (pattern and (pattern.search(path) or pattern.search(self.target)))
                    or self.types() & ARCHIVE_TYPES or ARCHIVE_TEXT.search(head)
                    or ARCHIVE_NOTICE.search("\n".join(self.content.main_blocks())))


def gap(a, b):
    """Fewest days between any reading of a and any reading of b (0 when they overlap)."""
    return min(max((y[0] - x[1]).days, (x[0] - y[1]).days, 0) for x in a for y in b)


def said(entry):
    text, r = entry
    if len(r) > 1:
        return f"{text} (ambiguous: {r[0][0].isoformat()} or {r[1][0].isoformat()}; read day first)"
    return f"{text}"


def check_dates(doc, add):
    """F2 and F3."""
    named = [(f"visible {'modified' if k == 'mod' else 'published'} date", k, doc.one("visible", k)) for k in ("mod", "pub")]
    named += [(f"JSON-LD date{'Modified' if k == 'mod' else 'Published'}", k, doc.one("JSON-LD", k)) for k in ("mod", "pub")]
    sm = doc.sitemap and seo_diff.parse_date(doc.sitemap)
    if sm:
        named.append(("sitemap lastmod", "mod", (doc.sitemap, sm)))
    mods = [(n, e) for n, k, e in named if k == "mod" and e]
    pubs = {n.split()[0]: (n, e) for n, k, e in named if k == "pub" and e}
    clash = [f"{n1} {said(e1)} and {n2} {said(e2)} differ by {gap(e1[1], e2[1])} days"
             for i, (n1, e1) in enumerate(mods) for n2, e2 in mods[i + 1:] if gap(e1[1], e2[1]) > GAP_DAYS]
    ld_pub, ld_mod = doc.one("JSON-LD", "pub"), doc.one("JSON-LD", "mod")
    # more than one day, so a time zone difference alone is not reported
    if ld_pub and ld_mod and all((p[0] - m[1]).days > 1 for p in ld_pub[1] for m in ld_mod[1]):
        clash.append(f"JSON-LD dateModified {said(ld_mod)} is before datePublished {said(ld_pub)}")
    vp = pubs.get("visible")
    article = any(t.endswith(("Article", "BlogPosting")) for t in doc.types())
    if article and vp and ld_pub and gap(vp[1][1], ld_pub[1]) > GAP_DAYS:
        clash.append(f"visible published date {said(vp[1])} and JSON-LD datePublished {said(ld_pub)} differ by {gap(vp[1][1], ld_pub[1])} days")
    if clash:
        add("F2", doc.target, "dates disagree: " + "; ".join(clash),
            "Find which source is wrong (template, plugin or sitemap setting). If no real update was made, remove that claim; "
            "if the page needs one, make a real update.")
    future = []
    every = [(f"{src} {'modified' if k == 'mod' else 'published'}", e) for (src, k), found in doc.dates.items() for e in found]
    if sm:
        every.append(("sitemap lastmod", (doc.sitemap, sm)))
    for n, e in every:
        if all(lo > doc.today for lo, _ in e[1]):
            future.append(f"{n} {said(e)}")
    if future:
        add("F3", doc.target, f"future date ({MISLEADS}): " + "; ".join(dict.fromkeys(future)), "Remove the claim and find what sets it. " + FIX)


def check_years(doc, add):
    """F4."""
    head = "\n".join(dict.fromkeys([doc.page.title, *doc.page.h1]))
    body = seo_diff.DATE_RE.sub(" . ", "\n".join(doc.content.main_blocks()))       # a full date is a record, not a claim
    hits = stale_years(head, doc.today, STALE + [TITLE_YEAR]) + stale_years(body, doc.today, STALE, history_ok=True)
    hits = list(dict.fromkeys(hits))
    if hits:
        add("F4", doc.target, "old year on a page meant to be current: " + " | ".join(hits[:4]) + (f" (and {len(hits) - 4} more)" if len(hits) > 4 else ""),
            "Check the facts and make a real update, or remove the year claim. If the page is a record, say so on the page.")


def history(folder, doc):
    """Earlier snapshots of this page, oldest first, as (date taken, snapshot)."""
    f = seo_diff.history_file(folder, doc.target)
    if not f.exists():
        return []
    out = []
    try:
        for s in json.loads(read_text_any(f)).get("snapshots", []):
            r = seo_diff.parse_date(s.get("taken", ""))
            if r and 200 <= s.get("status", 200) < 300 and r[0][0] <= doc.today:
                out.append((s["taken"], r[0][0], s))
    except (ValueError, TypeError, AttributeError, OSError):
        return []
    return [(day, s) for _, day, s in sorted(out, key=lambda x: x[0])]


def moved(old, new):
    """Date fields that went forward between two snapshots."""
    out = []
    for key, name in (("ld_mod", "JSON-LD dateModified"), ("vis_mod", "visible modified date"),
                      ("ld_pub", "JSON-LD datePublished"), ("vis_pub", "visible published date")):
        a, b = (old.get("dates") or {}).get(key), (new.get("dates") or {}).get(key)
        if a and b:
            x, y = max(a), max(b)
            n = min(len(x), len(y))         # a month-only date cannot show movement within the month
            if y[:n] > x[:n]:
                out.append(f"{name} {x} -> {y}")
    return out


def same_text(a, b):
    """True, False or None (cannot tell). Changed figures count as changed text."""
    fa, fb = a.get("main"), b.get("main")
    score = seo_diff.similarity(fa, fb)
    if score is not None and min(fa["words"], fb["words"]) >= MIN_WORDS:
        return score >= SAME_TEXT and fa.get("nums") == fb.get("nums")
    return True if a.get("body_hash") and a.get("body_hash") == b.get("body_hash") else None


def enough_text(snap):
    """A script-built shell or image page has too little text to say it did not change."""
    return (snap.get("main") or {}).get("words", 0) >= MIN_WORDS


def check_f1(doc, past, add):
    """True when two snapshots could be compared."""
    chain = [s for _, s in past] + [doc.snap]
    compared = False
    for i in range(len(chain) - 1, 0, -1):
        old, new = chain[i - 1], chain[i]
        if "dates" not in old or "dates" not in new or same_text(old, new) is None or not (enough_text(old) and enough_text(new)):
            continue
        compared = True
        changes = moved(old, new)
        if not changes:
            continue
        # only the latest date move matters, and the text must still match what it was before that move
        if same_text(old, new) and same_text(old, doc.snap):
            score = seo_diff.similarity(old.get("main"), new.get("main"))
            add("F1", doc.target, f"date moved but the main text did not ({'' if score is None else f'about {score:.0%} the same, '}"
                f"{MISLEADS}): " + "; ".join(changes), FIX)
        break
    return compared


def check_f7(doc, past, stats, add):
    """False when there is not enough history."""
    if not past:
        return False
    since = None
    for day, s in reversed(past):
        same = same_text(s, doc.snap)
        if same is not True:
            break
        since = day
    oldest = past[0][0]
    if since and (doc.today - since).days >= STALE_DAYS and stats and enough_text(doc.snap):
        pos, imp = stats
        add("F7", doc.target, f"worth a real review: main text unchanged since at least {since}, average position {pos:.1f}, {imp:,.0f} impressions",
            "Check the facts. If something has changed, make a real update; if it is all still right, leave it alone.")
    return (doc.today - oldest).days >= STALE_DAYS


def key_of(url):
    u = urllib.parse.urlsplit(url)
    path = re.sub(r"/index\.html?$", "/", u.path or "/")
    return norm_host(url) + (path.rstrip("/") or "/") + ("?" + u.query if u.query else "")


def gsc_candidates(path):
    """{page key: (position, impressions)} for pages at position 4 to 12 with high impressions for this site."""
    rows, info = load(path, need_ctr=False)
    for w in info["warnings"]:
        print("WARNING (gsc):", w)
    agg = {}
    for r in rows:
        if r["page"].startswith("http") and r["imp"] > 0:
            a = agg.setdefault(key_of(r["page"]), [0.0, 0.0])
            a[0] += r["imp"]; a[1] += r["pos"] * r["imp"]
    if rows and not any(r["pos"] for r in rows):
        print("NOTE: F7 not checked: the GSC export has no position column.")
        return {}
    if len(agg) < 4:
        print("NOTE: F7 not checked: the GSC export needs a page column with at least 4 pages.")
        return {}
    cut = sorted(v[0] for v in agg.values())[int(len(agg) * 0.75)]
    return {k: (s / i, i) for k, (i, s) in agg.items() if i >= cut and 4 <= s / i <= 12}


def has_author(doc):
    by_id = {n.get("@id"): n for n in doc.nodes if n.get("@id") and n.get("name")}

    def named(v):
        if isinstance(v, list):
            return any(named(x) for x in v)
        if isinstance(v, dict):
            # a full-address @id usually points at a business or person defined on another page: not proof of a missing author
            return bool(v.get("name")) or v.get("@id") in by_id or bool(re.match(r"https?://", str(v.get("@id") or "")))
        return bool(str(v or "").strip())
    if doc.marked_author or doc.page.meta.get("author", "").strip() or any(named(n.get("author")) for n in doc.nodes):
        return True
    if any("author" in rel.split() for _, _, rel in doc.content.links):
        return True
    # a visible byline anywhere: "By Jane Citizen", "Written by ..."
    return any(re.search(r"(?:^|[|•·,\u2013\u2014-]\s*|\b(?i:posted|published)\s+|\b20\d\d\s+)(?i:written by|reviewed by|author:?|by)\s+[A-Z]", t) for t, _ in doc.content.blocks)


class Links:
    """Outbound link checks: each URL once, at least a second between requests to one real host."""
    def __init__(self, limit=100):
        self.seen, self.last, self.limit, self.unsure = {}, {}, limit, {}

    def status(self, url):
        if url not in self.seen:
            if len(self.seen) >= self.limit:
                self.unsure[url] = "not checked, link limit reached"
                return None
            p = urllib.parse.urlsplit(url)
            if p.hostname not in LOCAL:
                wait = self.last.get(p.netloc, 0) + 1 - time.time()
                if wait > 0:
                    time.sleep(wait)
            # a non-ASCII address must be percent-encoded or urllib cannot request it
            self.seen[url] = fetch_bytes(urllib.parse.quote(url, safe=":/?&=%#+,;@!$'()*[]~-._"), timeout=15, limit=1000)[0]
            self.last[p.netloc] = time.time()
        st = self.seen[url]
        if not (200 <= st < 400 or st in (404, 410)):
            self.unsure[url] = f"HTTP {st}" if st else "no response or timeout"
        return st


def outbound(doc):
    """External links in the main content (not menus, footers, sidebars or social buttons)."""
    out = []
    for href, inside, _ in doc.content.links:
        if inside & {"nav", "header", "footer", "aside"}:
            continue
        try:
            u = urllib.parse.urljoin(doc.base, href) if doc.base else href
            p = urllib.parse.urlsplit(u)
            if p.scheme in ("http", "https") and p.netloc and not (doc.url and norm_host(u) == norm_host(doc.url)) \
                    and not SOCIAL.search((p.hostname or "").lower()):
                out.append(urllib.parse.urldefrag(u)[0])
        except ValueError:
            pass
    return list(dict.fromkeys(out))


def check_evidence(doc, links, add):
    """F6."""
    if links:
        broken = [f"{u} (HTTP {st})" for u in outbound(doc) for st in [links.status(u)] if st in (404, 410)]
        if broken:
            add("F6", doc.target, "broken source link(s): " + "; ".join(broken), "Replace with the current source, or remove the claim it supported.")
    article = any(t.endswith(("Article", "BlogPosting")) for t in doc.types())
    if article and not doc.ld_broken and not has_author(doc):
        add("F6", doc.target, "article with no named author", "Name the person or business that wrote or checked it, only if that is true.")


def check_shared(label, dates, add):
    """F5: dates is [iso day] for one source."""
    if len(dates) >= SHARED_MIN:
        day, n = collections.Counter(dates).most_common(1)[0]
        if n >= SHARED * len(dates):
            add("F5", "(site)", f"{n} of {len(dates)} {label} dates are {day}, which suggests an automatic bump",
                "Check what sets this date (build step, plugin or bulk save). It should only record real edits; otherwise remove it.")


def read_sitemap(src, limit):
    """[(url, lastmod)] from a sitemap URL, or from a local sitemap file (child sitemaps are not followed)."""
    errors = []
    if src.startswith("http"):
        urls = sitemap_check.collect(src, limit, errors)
    else:
        try:
            xml = read_text_any(src)
        except OSError as e:
            return [], [f"{src}: {e.strerror}"]
        urls = []
        for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
            loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block, re.S)
            lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block, re.S)
            if loc:
                urls.append((loc[1].strip(), lm[1].strip() if lm else ""))
        if not urls:
            errors.append(f"{src}: no <url> entries")
    return [(html.unescape(u), lm) for u, lm in urls], errors


def main(argv=None):
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("targets", nargs="*"); ap.add_argument("--sitemap"); ap.add_argument("--history"); ap.add_argument("--gsc")
    ap.add_argument("--archive-pattern"); ap.add_argument("--today"); ap.add_argument("--out"); ap.add_argument("--check-links", action="store_true")
    ap.add_argument("--max", type=int, default=200); ap.add_argument("--delay", type=float, default=0.5); ap.add_argument("--allow-unclosed", action="store_true")
    a = ap.parse_args(argv)
    try:
        today = datetime.date.fromisoformat(a.today) if a.today else datetime.date.today()
        pattern = re.compile(a.archive_pattern, re.I) if a.archive_pattern else None
    except (ValueError, re.error) as e:
        print("error: bad --today or --archive-pattern:", e, file=sys.stderr)
        return 2
    if a.max < 1:
        print("error: --max must be 1 or more", file=sys.stderr)
        return 2
    if a.history and not os.path.isdir(a.history):
        print(f"error: --history {a.history} is not a folder", file=sys.stderr)
        return 2
    lastmods, sm_dates, targets = {}, [], list(a.targets)
    if a.sitemap:
        urls, errors = read_sitemap(a.sitemap, max(a.max, 50000))
        for e in errors:
            print("NOTE: sitemap:", e)
        if not urls:
            print("error: could not read the sitemap", file=sys.stderr)
            return 2
        lastmods = {key_of(u): lm for u, lm in urls if lm}
        sm_dates = [r[0][0].isoformat() for _, lm in urls for r in [seo_diff.parse_date(lm)] if r]
        if not targets:
            targets = [u for u, _ in urls][:a.max]
            if len(urls) > a.max:
                print(f"NOTE: the sitemap has {len(urls)} URLs; only the first {a.max} are audited (--max).")
    if not targets:
        print(__doc__)
        return 2
    candidates = {}
    if a.gsc:
        try:
            candidates = gsc_candidates(a.gsc)
        except (GscError, OSError, ValueError, TypeError, AttributeError, csv.Error) as e:
            print(f"error: --gsc: {e}", file=sys.stderr)
            return 2
    found = []
    add = lambda sid, url, detail, action: found.append((sid, url, detail, action))
    links = Links() if a.check_links else None
    docs, no_f1, no_f7, last = [], 0, 0, 0.0
    for t in dict.fromkeys(targets):
        if t.startswith("http") and urllib.parse.urlsplit(t).hostname not in LOCAL:
            time.sleep(max(0, last + a.delay - time.time()))
            last = time.time()
        try:
            st, fin, hdr, body = seo_diff.load_page(t, a.allow_unclosed)
            if not 200 <= st < 300:
                print(f"NOTE: not audited: {t}: HTTP {st}")
                continue
        except (seo_diff.Refused, ValueError) as e:       # ValueError: an address urllib cannot use
            print(f"NOTE: not audited: {t}: {e}")
            continue
        doc = Doc(t, st, fin, hdr, body, today)
        doc.sitemap = next((lastmods[key_of(u)] for u in (t, doc.url) if u.startswith("http") and key_of(u) in lastmods), "")
        docs.append(doc)
        check_dates(doc, add)
        archive = doc.is_archive(pattern)
        if not archive:
            check_years(doc, add)
        check_evidence(doc, links, add)
        past = history(a.history, doc) if a.history else []
        if not (a.history and check_f1(doc, past, add)):
            no_f1 += 1
        if not archive:
            stats = next((candidates[key_of(u)] for u in (doc.url, t) if u.startswith("http") and key_of(u) in candidates), None)
            if not (a.history and check_f7(doc, past, stats, add)):
                no_f7 += 1
    if not docs:
        print("error: no page could be read", file=sys.stderr)
        return 2
    check_shared("sitemap lastmod", sm_dates, add)
    check_shared("page dateModified", [e[1][0][0].isoformat() for d in docs for e in [d.one("JSON-LD", "mod")] if e], add)

    found.sort(key=lambda f: (f[0], f[1]))
    print(f"Freshness audit of {len(docs)} page(s), as at {today}: {len(found)} finding(s)")
    for sid, url, detail, action in found:
        print(f"[{sid}] {url}\n   {detail}\n   Do: {action}")
    if found:
        print(HEURISTICS)
    if no_f1:
        print(f"F1 not checked on {no_f1} page(s): not enough history" + (" (needs an earlier seo_diff.py snapshot with a text fingerprint; older ones have none)." if a.history else " (no --history)."))
    if no_f7:
        print(f"F7 not checked on {no_f7} page(s): not enough history (needs snapshots 12 months back)" + ("" if a.gsc else " and --gsc") + ".")
    elif not a.gsc:
        print("F7 not checked: no --gsc export.")
    if not links:
        print("F6 source links not checked: add --check-links (fetches the pages you link to).")
    elif links.unsure:
        print(f"Could not check {len(links.unsure)} link(s), which is not the same as broken:")
        for u, why in list(links.unsure.items())[:20]:
            print(f"   {u}: {why}")
    if a.out:
        try:
            with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(["id", "url", "finding", "action"])
                # a leading = + - @ would run as a formula in a spreadsheet
                w.writerows([["'" + c if c[:1] in "=+-@" else c for c in row] for row in found])
        except OSError as e:
            print(f"error: --out {a.out}: {e.strerror}", file=sys.stderr)
            return 2
        print("saved", a.out)
    return 1 if found else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
