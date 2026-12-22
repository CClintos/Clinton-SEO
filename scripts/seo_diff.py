#!/usr/bin/env python3
"""Before and after comparison of SEO-critical page elements (drift check, 17 rules).
Usage: seo_diff.py snap URL_OR_FILE... [--out before.json] [--history DIR] [--perf perf.json]
       seo_diff.py diff before.json after.json
       seo_diff.py diff --history DIR          (compares the last two snapshots of each URL)
Run snap before a change and again after; diff shows exactly what moved. Accepts URLs or local .html files.
--perf adds the figures saved by performance_check.py --save, for the speed rules.
--allow-unclosed accepts HTML with no closing </html> tag (otherwise treated as a cut-off fetch).
A truncated or failed fetch is refused (exit 2) and nothing is written.
Each snapshot also keeps the page's labelled and JSON-LD dates and a hashed fingerprint of the main text (dates,
header, footer and navigation removed; no page text is stored) for freshness_audit.py --history.
Severity: CRITICAL [HIGH] check today, WARNING [MED] check within a week, INFO [LOW] for awareness."""
import sys, os, json, hashlib, re, argparse, datetime, difflib, pathlib, urllib.request, urllib.error, urllib.parse
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import UA, decode_bytes, parse, read_text_any

LIMIT = 3_000_000
ERROR_EXIT = 2


class Refused(Exception):
    pass


def get(url, timeout=20):
    """(status, final_url, headers, body). Raises Refused when the body is incomplete or there is no response."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        try:
            r = urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            return e.code, url, dict(e.headers or {}), ""
        with r:
            raw = r.read(LIMIT + 1)
            want = r.headers.get("Content-Length")
            if len(raw) > LIMIT:
                raise Refused(f"page is larger than {LIMIT:,} bytes, so it would be cut off")
            if want and want.isdigit() and len(raw) < int(want):
                raise Refused(f"truncated: {len(raw):,} of {int(want):,} bytes arrived")
            return r.status, r.geturl(), dict(r.headers), decode_bytes(raw, r.headers.get_content_charset())
    except Refused:
        raise
    except Exception as e:
        raise Refused(f"fetch failed or was truncated ({type(e).__name__})")


def absolute(href, base):
    if not href:
        return ""
    u = urllib.parse.urlsplit(urllib.parse.urljoin(base, href.strip()) if base.startswith("http") else href.strip())
    if u.scheme.lower() not in ("http", "https"):
        return u.geturl()
    return urllib.parse.urlunsplit((u.scheme.lower(), u.netloc.lower(), u.path or "/", u.query, ""))


def canon_json(block):
    try:
        return json.dumps(json.loads(block), sort_keys=True, ensure_ascii=False)
    except ValueError:
        return " ".join(block.split())


# ---- dates and main-text fingerprint (used by freshness_audit.py) ----
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
_MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?"
DATE_PAT = (r"(?:\b(?:19|20)\d\d-\d\d-\d\d(?:T[\d:.]+(?:Z|[+-]\d\d:?\d\d)?)?"
            r"|\b\d{1,2}(?:st|nd|rd|th)?(?:\s+of)?\s+" + _MON + r",?\s+(?:19|20)\d\d\b"
            r"|\b" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?,?\s+(?:19|20)\d\d\b"
            r"|\b" + _MON + r",?\s+(?:19|20)\d\d\b"
            r"|(?<![\d/.-])\d{1,2}(?P<sep>[/.-])\d{1,2}(?P=sep)(?:19|20)\d\d(?![\d/-]))")
DATE_RE = re.compile(DATE_PAT, re.I)


def parse_date(text):
    """Readings of one date as [(first_day, last_day)], day first (Australian). Two readings mean the date
    is ambiguous (the day-first one comes first). Empty when it is not a real date. Month-only dates span the month."""
    t = str(text).strip().lower()
    day = datetime.date
    m = re.match(r"((?:19|20)\d\d)-(\d\d)(?:-(\d\d))?", t)
    found = []
    try:
        if m:
            found = [(int(m[1]), int(m[2]), int(m[3]) if m[3] else None)]
        elif re.fullmatch(r"\d{1,2}[/.-]\d{1,2}[/.-](?:19|20)\d\d", t):
            a, b, y = (int(v) for v in re.split(r"[/.-]", t))
            found = [(y, mo, d) for d, mo in ((a, b), (b, a)) if mo <= 12]
            found = list(dict.fromkeys(found))
        else:
            mon = re.search(r"[a-z]{3,}", re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", t).replace(" of ", " "))
            nums = re.findall(r"\d+", t)
            if mon and mon[0][:3] in MONTHS and nums:
                found = [(int(nums[-1]), MONTHS.index(mon[0][:3]) + 1, int(nums[0]) if len(nums) > 1 else None)]
    except ValueError:
        return []
    out = []
    for y, mo, d in found:
        try:
            lo = day(y, mo, d or 1)
            hi = lo if d else day(y + mo // 12, mo % 12 + 1, 1) - datetime.timedelta(days=1)
            out.append((lo, hi))
        except ValueError:
            pass
    return out


def iso(reading):
    lo, hi = reading
    return lo.isoformat() if lo == hi else lo.isoformat()[:7]


VOID = set("area base br col embed hr img input link meta source track wbr param".split())
BLOCK = set("address article aside blockquote body br caption dd details div dl dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 "
            "header hr li main nav ol p pre section summary table tbody td th thead tr ul".split())
ROLES = {"navigation": "nav", "contentinfo": "footer", "banner": "header", "complementary": "aside", "main": "main"}
SIDE = re.compile(r"(comments?|comment-(list|area)|comments-area|sidebar|widget-area|related(-posts)?|recent-posts|reviews?|testimonials?)", re.I)


class Content(HTMLParser):
    """Text blocks and links, each with the set of landmarks they sit inside (nav, header, footer, aside, main, article).
    Sidebars, comments and customer reviews count as aside."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.blocks, self.links, self.has_main, self._buf, self._where = [], [], [], False, [], frozenset()

    def _inside(self):
        return frozenset(k for _, k in self.stack if k)

    def _flush(self):
        text = " ".join("".join(self._buf).split())
        if text:
            self.blocks.append((text, self._where))
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in BLOCK:
            self._flush()
        if tag == "a" and a.get("href"):
            self.links.append((a["href"].strip(), self._inside(), a.get("rel", "").lower()))
        if tag in VOID:
            return
        kind = tag if tag in ("nav", "header", "footer", "aside", "main", "article") else ROLES.get(a.get("role", "").lower())
        if tag in ("script", "style", "noscript", "template", "svg"):
            kind = "skip"
        elif tag not in ("html", "body", "main") and any(SIDE.fullmatch(c) for c in (a.get("class", "") + " " + a.get("id", "")).split()):
            kind = "aside"
        self.has_main |= kind == "main"
        self.stack.append((tag, kind))

    def handle_endtag(self, tag):
        if tag in BLOCK:
            self._flush()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        inside = self._inside()
        if "skip" in inside:
            return
        if not self._buf:
            self._where = inside
        self._buf.append(data)

    def main_blocks(self):
        return [t for t, w in self.blocks if not w & {"nav", "header", "footer", "aside"} and (not self.has_main or "main" in w)]

    def byline_blocks(self):
        """Where a page's own dates can be: not navigation, footer or sidebars; a header only inside main or article."""
        return [t for t, w in self.blocks if not w & {"nav", "footer", "aside"} and ("header" not in w or w & {"main", "article"})]


def content_of(html):
    c = Content()
    c.feed(html)
    c.close()
    c._flush()
    return c


# A date counts as the page's own only when labelled, at the start of a line or after punctuation.
LABEL = re.compile(r"(?:^|(?<=[|•·(\[,.;:\u2013\u2014-])|(?<=\d\d\d\d ))\s*(?:(?:this\s+)?(?:page|article|post|guide)\s+)?(?:(?:first|last|originally)\s+)?"
                   r"(?P<kind>updated|reviewed|modified|revised|published|posted)(?:\s+date)?(?:\s+by\s+[^|•·,:;]{2,40}?)??(?:\s+on)?"
                   r"\s*[:\u2013\u2014-]?\s*(?P<date>" + DATE_PAT + ")", re.I)


def visible_dates(content):
    """[(kind, text as written)] for labelled dates; kind is 'mod' or 'pub'."""
    return [("pub" if m["kind"].lower() in ("published", "posted") else "mod", m["date"])
            for t in content.byline_blocks() for m in LABEL.finditer(t) if not in_prose(t, m)]


def in_prose(t, m):
    """'The Code, published 5 May 2020, sets...' dates the Code, not the page."""
    before = t[:m.start()].rstrip()
    return before.endswith((",", "(")) and (len(before) > 60 or bool(re.match(r"\)?,?\s*(?!(?:by|at|in|and)\b)[a-z]", t[m.end():])))


PAGE_TYPES = re.compile(r"(Page|Article|Posting|CreativeWork|Report|Guide|HowTo)$")


def ld_nodes(blocks):
    """(nodes, broken): every JSON-LD object outside reviews and comments, and whether any block would not parse."""
    nodes, broken = [], False

    def walk(v):
        if isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            nodes.append(v)
            for k, x in v.items():
                if k not in ("review", "reviews", "comment", "comments"):
                    walk(x)
    for b in blocks:
        if b.strip():
            try:
                walk(json.loads(b))
            except ValueError:
                broken = True
    return nodes, broken


def types_of(node):
    t = node.get("@type")
    return [str(x) for x in (t if isinstance(t, list) else [t]) if x]


def ld_dates(nodes):
    """[(kind, text)] from dateModified and datePublished on page or article nodes."""
    return [(kind, str(n[key])) for n in nodes if any(PAGE_TYPES.search(t) for t in types_of(n))
            for key, kind in (("dateModified", "mod"), ("datePublished", "pub")) if isinstance(n.get(key), str)]


def page_dates(page, content):
    """Dates a snapshot keeps: {'ld_mod': [...], 'ld_pub': [...], 'vis_mod': [...], 'vis_pub': [...]}, ISO, day first."""
    out = {}
    for src, found in (("ld", ld_dates(ld_nodes(page.jsonld)[0])), ("vis", visible_dates(content))):
        for kind in ("mod", "pub"):
            out[f"{src}_{kind}"] = sorted({iso(r[0]) for k, t in found if k == kind for r in [parse_date(t)] if r})[-20:]
    return out


SKETCH = 2000       # smallest shingle hashes kept, so the file stays small on long pages
YEAR = re.compile(r"(?<![$\d.,])\b(?:19|20)\d\d\b(?![.,]?\d)")


def fingerprint(content):
    """Compact main-text fingerprint: hashed 3-word shingles (dates and years removed), and a hash of the other numbers."""
    text = YEAR.sub(" ", DATE_RE.sub(" ", "\n".join(content.main_blocks()))).lower()
    words = re.findall(r"[^\W_]+(?:'[^\W_]+)?", text)
    hashes = sorted({hashlib.blake2b(" ".join(words[i:i + 3]).encode(), digest_size=4).hexdigest() for i in range(max(0, len(words) - 2))})
    nums = " ".join(sorted(w for w in words if w.isdigit()))
    return dict(v=1, words=len(words), sh="".join(hashes[:SKETCH]), nums=hashlib.md5(nums.encode()).hexdigest()[:10])


def similarity(a, b):
    """Estimated share of shingles in common (0 to 1) between two fingerprints, or None when they cannot be compared."""
    if not a or not b or a.get("v") != b.get("v") or not a.get("sh") or not b.get("sh"):
        return None
    x, y = ({f["sh"][i:i + 8] for i in range(0, len(f["sh"]), 8)} for f in (a, b))
    low = sorted(x | y)[:SKETCH]
    return sum(1 for h in low if h in x and h in y) / len(low)


def load_page(target, allow_unclosed=False):
    """(status, final_url, headers, body) of a URL or local file. Raises Refused for a failed or cut-off page."""
    if target.startswith("http"):
        st, fin, hdr, body = get(target)
    else:
        try:
            st, fin, hdr, body = 200, target, {}, read_text_any(target)
        except OSError as e:
            raise Refused(f"cannot read file ({e.strerror})")
    ok = 200 <= st < 300
    if ok and not body.strip():
        raise Refused("empty body")
    if ok and not allow_unclosed and re.search(r"<html[\s>]", body, re.I) and not re.search(r"</html\s*>", body, re.I):
        raise Refused("no closing </html> tag, so the page looks cut off (--allow-unclosed if it is really written that way)")
    return st, fin, hdr, body


def snap(target, allow_unclosed=False):
    return snapshot_of(*load_page(target, allow_unclosed))


def snapshot_of(st, fin, hdr, body):
    p = parse(body)
    xr = {k.lower(): v for k, v in hdr.items()}.get("x-robots-tag", "").lower()
    blocks = sorted(canon_json(b) for b in p.jsonld if b.strip())
    out = dict(status=st, final_url=fin, title=p.title, description=p.meta.get("description", ""), h1=p.h1, h2_count=len(p.h2), h2=p.h2,
                canonical=absolute(p.canonical, fin), robots=", ".join(v for v in (p.meta.get("robots", ""), p.meta.get("googlebot", "")) if v),
                noindex_header=bool(re.search(r"\b(noindex|none)\b", xr)),
                og={k: v for k, v in p.meta.items() if k.startswith("og:")},
                words=len(p.words()), jsonld_types=sorted(set(re.findall(r'"@type"\s*:\s*"([^"]+)"', " ".join(p.jsonld)))),
                jsonld_count=len(blocks), jsonld_hash=hashlib.md5("\n".join(blocks).encode()).hexdigest()[:10] if blocks else "",
                links=len(p.links), tel_links=sum(1 for l in p.links if l["href"].startswith("tel:")),
                forms=len(p.forms), imgs_no_alt=sum(1 for i in p.imgs if not (i.get("alt") or "").strip()),
                body_hash=hashlib.md5(" ".join(p.words()).encode()).hexdigest()[:10])
    if 200 <= st < 300:
        c = content_of(body)
        out.update(main=fingerprint(c), dates=page_dates(p, c))
    return out


def noindex(s):
    return bool(re.search(r"\b(noindex|none)\b", s.get("robots", "").lower())) or bool(s.get("noindex_header"))


def compare(a, b):
    """List of (severity, rule, message). Rule 0 marks an extra difference outside the 17 rules."""
    out = []
    add = lambda sev, rule, msg: out.append((sev, rule, msg))
    ch = lambda k: a.get(k) != b.get(k)
    show = lambda k: f"{k}: {a.get(k)!r} -> {b.get(k)!r}"
    sa, sb = a.get("status", 200), b.get("status", 200)
    if 200 <= sa < 300 and sb >= 400:
        add("CRITICAL", 8, show("status"))
        return out          # the other elements of an error page say nothing about the real page
    if sa != sb:
        add("INFO", 0, show("status"))
    had = a.get("jsonld_count", len(a.get("jsonld_types", [])))
    has = b.get("jsonld_count", len(b.get("jsonld_types", [])))
    if had and not has:
        add("CRITICAL", 1, "schema removed: " + show("jsonld_types"))
    elif has and not had:
        add("INFO", 15, "schema added: " + show("jsonld_types"))
    elif had and (ch("jsonld_types") or ch("jsonld_hash")):
        add("WARNING", 14, "schema modified: " + (show("jsonld_types") if ch("jsonld_types") else "same types, different content"))
    if a.get("canonical") and not b.get("canonical"):
        add("CRITICAL", 3, "canonical removed: " + show("canonical"))
    elif ch("canonical") and a.get("canonical"):
        add("CRITICAL", 2, "canonical changed: " + show("canonical"))
    elif ch("canonical"):
        add("INFO", 0, "canonical added: " + show("canonical"))
    if noindex(b) and not noindex(a):
        add("CRITICAL", 4, f"noindex added: robots {b.get('robots')!r}, X-Robots-Tag noindex {b.get('noindex_header')}")
    elif ch("robots") or ch("noindex_header"):
        add("INFO", 0, show("robots") + "; " + show("noindex_header"))
    h1a, h1b = [h for h in a.get("h1", []) if h], [h for h in b.get("h1", []) if h]
    if h1a and not h1b:
        add("CRITICAL", 5, "H1 removed: " + show("h1"))
    elif h1a and h1b and difflib.SequenceMatcher(None, h1a[0].casefold(), h1b[0].casefold()).ratio() < 0.5:
        add("CRITICAL", 6, "H1 changed a lot: " + show("h1"))
    elif ch("h1"):
        add("INFO", 0, show("h1"))
    if a.get("title") and not b.get("title"):
        add("CRITICAL", 7, "title removed: " + show("title"))
    elif ch("title"):
        add("WARNING", 9, show("title"))
    if ch("description"):
        add("WARNING", 10, show("description"))
    pa, pb = a.get("perf") or {}, b.get("perf") or {}
    for name, keys, floor in (("LCP", ("field_lcp_ms", "lcp_ms"), 0), ("INP", ("field_inp_ms",), 0), ("CLS", ("field_cls", "cls"), 0.01)):
        k = next((k for k in keys if pa.get(k) is not None and pb.get(k) is not None), None)
        if k and pb[k] - pa[k] > floor and pb[k] > pa[k] * 1.2:
            add("WARNING", 11, f"{name} over 20% worse ({'field' if k.startswith('field_') else 'lab'} {k}): {pa[k]} -> {pb[k]}")
    if pa.get("performance") is not None and pb.get("performance") is not None and pa["performance"] - pb["performance"] >= 10:
        add("WARNING", 12, f"Lighthouse performance (lab) down: {pa['performance']} -> {pb['performance']}")
    if a.get("og") and not b.get("og", {}):
        add("WARNING", 13, "Open Graph tags removed")
    elif ch("og") and "og" in a:
        add("INFO", 0, "Open Graph tags changed")
    if ch("h2") and "h2" in a:
        add("INFO", 16, show("h2"))
    elif ch("h2_count"):
        add("INFO", 16, show("h2_count"))
    if ch("body_hash"):
        add("INFO", 17, "page text changed: " + show("body_hash"))
    for k in ("final_url", "words", "links", "tel_links", "forms", "imgs_no_alt"):
        if ch(k):
            add("INFO", 0, show(k))
    return out


TAG = {"CRITICAL": "HIGH", "WARNING": "MED", "INFO": "LOW"}


def history_file(folder, target):
    slug = re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"^https?://", "", target)).strip("-")[-60:]
    return pathlib.Path(folder) / f"{slug}-{hashlib.md5(target.encode()).hexdigest()[:8]}.json"


def report(pairs, only):
    n, order = 0, ["CRITICAL", "WARNING", "INFO"]
    found = [(order.index(s), u, s, r, m) for u, a, b in pairs for s, r, m in compare(a, b)]
    for _, u, sev, rule, msg in sorted(found, key=lambda f: (f[0], f[1])):
        n += 1
        print(f"[{TAG[sev]}] {sev}{f' rule {rule}' if rule else ''}: {u}\n   {msg}")
    for u in only:
        print("ONLY IN ONE SNAPSHOT:", u)
    counts = {s: sum(1 for f in found if f[2] == s) for s in order}
    print(f"{n} difference(s): " + ", ".join(f"{v} {k}" for k, v in counts.items()) + ". CRITICAL items are usually accidental: check them first.")


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("cmd", nargs="?"); ap.add_argument("targets", nargs="*")
    ap.add_argument("--out"); ap.add_argument("--history"); ap.add_argument("--perf"); ap.add_argument("--allow-unclosed", action="store_true")
    a = ap.parse_args()
    if a.cmd == "snap" and a.targets:
        perf = json.loads(read_text_any(a.perf)) if a.perf else {}
        snaps, refused = {}, []
        for t in a.targets:
            try:
                snaps[t] = snap(t, a.allow_unclosed)
                if t in perf:
                    snaps[t]["perf"] = perf[t]
            except Refused as e:
                refused.append(f"REFUSED {t}: {e}")
        if refused:
            print("\n".join(refused) + "\nNo baseline written. Fix the fetch and run snap again.")
            return ERROR_EXIT
        if a.history:
            os.makedirs(a.history, exist_ok=True)
            now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
            for t, s in snaps.items():
                f = history_file(a.history, t)
                h = json.loads(read_text_any(f)) if f.exists() else {"url": t, "snapshots": []}
                h["snapshots"].append(dict(s, taken=now))
                f.write_text(json.dumps(h, indent=1, ensure_ascii=False), encoding="utf-8")
            print("history updated in", a.history, "for", len(snaps), "page(s)")
        if a.out or not a.history:
            out = a.out or "snapshot.json"
            with open(out, "w", encoding="utf-8") as f:
                json.dump(snaps, f, indent=1, ensure_ascii=False)
            print("saved", out, "for", len(snaps), "page(s)")
        return 0
    if a.cmd == "diff" and a.history and not a.targets:
        pairs, only = [], []
        for f in sorted(pathlib.Path(a.history).glob("*.json")):
            h = json.loads(read_text_any(f))
            s = h.get("snapshots", [])
            if len(s) > 1:
                print(f"{h['url']}: {s[-2].get('taken')} against {s[-1].get('taken')}")
                pairs.append((h["url"], s[-2], s[-1]))
            else:
                only.append(h.get("url", f.name))
        report(pairs, only)
        return 0
    if a.cmd == "diff" and len(a.targets) == 2:
        x, y = (json.loads(read_text_any(t)) for t in a.targets)
        report([(u, x[u], y[u]) for u in sorted(set(x) & set(y))], sorted(set(x) ^ set(y)))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
