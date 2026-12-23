#!/usr/bin/env python3
"""Full-site crawl and indexability audit (free, no API). Run only on sites you are authorised to audit.
Usage: crawl_audit.py https://example.com [--max 300] [--out crawl_out] [--delay 0.5] [--prospect]
         [--include REGEX] [--exclude REGEX] [--extract phone,abn,licence,name=REGEX] [--resume]
         [--rendered] [--browser PATH] [--topic-check] [--max-per-pattern 25]
Writes <out>/crawl.csv (one row per URL) and <out>/links.csv (src,dst,anchor), prints a summary. The script measures; you interpret.

What it does
- robots.txt is checked with RFC 9309 rules against this crawler's own user agent (a named group replaces *). Sitemaps come from robots.txt
  "Sitemap:" lines, /sitemap.xml and /sitemap_index.xml, including sitemap indexes and .gz files, so pages nothing links to are still found.
- Redirects are walked hop by hop: chain, loops (the same address twice), redirect to the home page. Each row has response milliseconds, click depth, the resolved
  canonical (self, other or cross-host) and the hreflang count.
- URLs are normalised (lower-case host, fragment and tracking parameters removed). Query-string URLs are counted, not crawled, unless listed
  in a sitemap. Calendar and facet traps are capped per URL pattern (--max-per-pattern).
- Flags: in the sitemap but noindex, not 200 or canonicalised elsewhere; linked but not in the sitemap; staging hosts (test., staging., dev.,
  preview., uat., beta., qa.) linked, canonicalised to or crawled indexable; soft 404 (200 with not-found content); paginated pages canonicalised
  elsewhere; templated metadata (description repeats the title or is a stock call to action).
- Be polite: --delay seconds between requests (default 0.5), 429 and 503 are retried with backoff and Retry-After.
  --prospect: for a site you do not yet manage: 1 request a second or slower, 200 page cap, normal pages only (no query URLs, no extraction,
  no rendering).
- --extract finds simple facts in the visible text: presets phone (Australian numbers), abn, licence, or name=REGEX.
- --rendered: if Chrome, Edge or Chromium is installed, loads up to 8 pages in a headless browser and reports what JavaScript changes
  (title, canonical, H1, links, words, forms). Skipped cleanly when no browser exists. A raw page with under 50 words or no links is warned.
- --topic-check: groups pages by first folder and flags sections whose titles do not match the site's main topic, spam vocabulary and language
  mismatches (hacked or abused sections, see references/20). Candidates only: a human decides.
- --resume continues a stopped crawl in the same --out folder.
Exit 0 when at least one page was read, 2 when none could be (no findings are printed, because an unread site is not a clean one)."""
import sys, os, re, csv, time, argparse, collections, shutil, subprocess, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, parse, decode_bytes, norm_host, UA
from _robots import parse_robots, allowed

TRACK = re.compile(r"^(utm_|gclid$|fbclid$|msclkid$|mc_|_ga$|yclid$|igshid$)", re.I)
STAGING = {"test", "staging", "stage", "dev", "preview", "uat", "beta", "qa"}
SKIP_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".zip", ".css", ".js", ".ico", ".xml", ".mp4", ".mp3", ".doc", ".docx", ".xls", ".xlsx", ".gz")
SOFT404 = re.compile(r"\b(page|content)? ?(not found|can.?t be found|cannot be found|doesn.?t exist|does not exist|no longer available|error 404|404)\b", re.I)
STOCK_CTA = re.compile(r"(contact us today|call us today|call today|get a free quote|get your free quote|learn more|find out more|book now|click here|read more)[.!\s]*$", re.I)
SPAM_WORDS = re.compile(r"\b(viagra|cialis|casino|poker|slot machine|free spins|payday loans?|porn|escort|replica watches?|cheap jerseys?|essay writing|buy followers|"
                        r"online betting|bitcoin casino|sports betting|loan approval|forex signals?|sildenafil|tadalafil)\b", re.I)
PRESETS = {
    "phone": r"(?:\(0\d\)|\b0[2-478])[\s-]?\d{4}[\s-]?\d{4}\b|\b1[38]00[\s-]?\d{3}[\s-]?\d{3}\b|\b13[\s-]?\d{2}[\s-]?\d{2}\b",
    "abn": r"\bABN[:\s]*(\d{2}\s?\d{3}\s?\d{3}\s?\d{3})\b",
    "licence": r"\blicen[cs]e\s*(?:no\.?|number|#)?\s*[:\-]?\s*([A-Z0-9][A-Z0-9-]{3,13})\b",
}
STOPW = set("the and for with your our you are from that this have will can all not about more what when where how why who services service near best "
            "home contact page pages blog news post posts privacy policy terms about us our team".split())


def log(*a):
    print(*a, flush=True)


def norm(u):
    """Lower-case scheme and host, drop the fragment and tracking parameters, keep the path as it is."""
    u, _ = urllib.parse.urldefrag(u.strip())
    p = urllib.parse.urlparse(u)
    q = [kv for kv in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not TRACK.match(kv[0])]
    return urllib.parse.urlunparse((p.scheme.lower(), p.netloc.lower(), p.path or "/", "", urllib.parse.urlencode(q), ""))


def key(u):
    """Comparison key: ignores scheme, www and a trailing slash."""
    p = urllib.parse.urlparse(u)
    host = p.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    return host + (p.path.rstrip("/") or "") + ("?" + p.query if p.query else "")


def pattern_of(u):
    p = urllib.parse.urlparse(u)
    path = re.sub(r"/\d+(?=/|$)", "/{n}", p.path)
    params = ",".join(sorted(k for k, _ in urllib.parse.parse_qsl(p.query, keep_blank_values=True)))
    return path + ("?" + params if params else "")


class Crawler:
    def __init__(self, args):
        self.a = args
        self.delay = max(args.delay, 1.0) if args.prospect else args.delay
        self.last = 0.0
        self.token = UA.split("/")[0]

    def request(self, url):
        """One request with polite delay and retry on 429/503. Returns (status, body_bytes, headers_lowercase, ms)."""
        for attempt in range(3):
            wait = self.delay - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            t0 = time.time()
            st, body, hdr = fetch_bytes(url, follow=False, headers=True)
            self.last = time.time()
            hdr = {k.lower(): v for k, v in hdr.items()}
            if st in (429, 503) and attempt < 2:
                ra = hdr.get("retry-after", "")
                time.sleep(min(30, int(ra) if ra.isdigit() else 2 ** (attempt + 1)))
                continue
            return st, body, hdr, int((self.last - t0) * 1000)
        return st, body, hdr, 0

    def get(self, url):
        """Follow redirects by hand. Returns dict(chain=[(status, url)], final=url, status, body_bytes, hdr, ms, loop)."""
        chain, cur, seen, loop = [], url, {norm(url)}, False     # whole addresses: http to https, www and a final slash are not loops
        total = 0
        for _ in range(8):
            st, body, hdr, ms = self.request(cur)
            total += ms
            loc = hdr.get("location")
            if 300 <= st < 400 and loc:
                nxt = norm(urllib.parse.urljoin(cur, loc))
                chain.append((st, nxt))
                if nxt in seen:
                    loop = True
                    return {"chain": chain, "final": nxt, "status": st, "body": b"", "hdr": hdr, "ms": total, "loop": loop}
                seen.add(nxt); cur = nxt
                continue
            return {"chain": chain, "final": cur, "status": st, "body": body, "hdr": hdr, "ms": total, "loop": loop}
        return {"chain": chain, "final": cur, "status": 0, "body": b"", "hdr": {}, "ms": total, "loop": True}


def read_sitemaps(cr, root, robots_text, host):
    """Return (urls {url: lastmod}, sitemaps_read, index_count, problems)."""
    cands = re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)", robots_text)
    cands = cands or [urllib.parse.urljoin(root, "/sitemap.xml"), urllib.parse.urljoin(root, "/sitemap_index.xml")]
    urls, read, indexes, problems, done = {}, 0, 0, [], set()
    queue = [(c, 0) for c in cands]
    while queue and read < 50:
        sm, depth = queue.pop(0)
        if sm in done:
            continue
        done.add(sm)
        r = cr.get(sm)
        st, body = r["status"], r["body"]
        if st != 200 or not body.strip():
            if sm in cands and len(cands) == 1 or st not in (404, 0):
                problems.append(f"{sm} returned {st}")
            continue
        text = decode_bytes(body, None)
        read += 1
        if "<sitemapindex" in text[:2000].lower() and depth < 3:
            indexes += 1
            for loc in re.findall(r"<sitemap>.*?<loc>\s*([^<\s]+)\s*</loc>", text, re.S | re.I):
                queue.append((loc, depth + 1))
        else:
            for m in re.finditer(r"<url>(.*?)</url>", text, re.S | re.I):
                loc = re.search(r"<loc>\s*([^<\s]+)\s*</loc>", m.group(1))
                lm = re.search(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", m.group(1))
                if loc and norm_host(loc.group(1)) == host and len(urls) < 20000:
                    urls[norm(loc.group(1))] = lm.group(1) if lm else ""
    return urls, read, indexes, problems


def canonical_kind(page_url, canon):
    if not canon:
        return "none"
    c = norm(urllib.parse.urljoin(page_url, canon))
    if key(c) == key(page_url):
        return "self"
    return "other" if norm_host(c) == norm_host(page_url) else "cross-host"


def analyse(url, final, resp, depth, extract):
    hdr, body = resp["hdr"], resp["body"]
    ctype = hdr.get("content-type", "")
    row = {"url": url, "status": resp["status"], "depth": depth, "ms": resp["ms"]}
    if not ("html" in ctype.lower() and resp["status"] == 200):
        return row, [], None
    cs = re.search(r"charset=([\w-]+)", ctype, re.I)
    text = decode_bytes(body, cs.group(1) if cs else None)
    p = parse(text)
    robots = p.meta.get("robots", "").lower(); xr = hdr.get("x-robots-tag", "").lower()
    canon = urllib.parse.urljoin(final, p.canonical) if p.canonical else ""
    row.update(title=p.title, title_len=len(p.title), description=p.meta.get("description", ""), desc_len=len(p.meta.get("description", "")),
               h1_count=len(p.h1), h1=(p.h1[0] if p.h1 else ""), canonical=canon, canonical_kind=canonical_kind(final, p.canonical),
               hreflang=len(re.findall(r"<link[^>]+hreflang=", text, re.I)), noindex=("noindex" in robots or "noindex" in xr),
               words=len(p.words()), imgs_no_alt=sum(1 for i in p.imgs if not (i.get("alt") or "").strip()), jsonld_blocks=len(p.jsonld),
               forms=len(p.forms), tel_links=sum(1 for l in p.links if l["href"].startswith("tel:")))
    m = re.search(r"<html[^>]*\blang=[\"']?([A-Za-z-]+)", text[:3000], re.I)
    row["lang"] = m.group(1).lower() if m else ""
    row["soft_404"] = "yes" if (SOFT404.search(p.title + " " + (p.h1[0] if p.h1 else "")) and row["words"] < 200) else ""
    row["raw_links"] = len(p.links)
    if extract:
        vis = " ".join(p.words())
        for name, rx in extract.items():
            found = []
            for mm in re.finditer(rx, vis, re.I):
                v = (mm.group(1) if mm.groups() else mm.group(0)).strip()
                if v and v not in found:
                    found.append(v)
            row["x_" + name] = "; ".join(found[:5])
    return row, p.links, p


def find_browser(explicit):
    cands = [explicit] if explicit else []
    cands += [os.environ.get("CRAWL_BROWSER", "")] if not explicit else []
    if not explicit:
        for n in ("google-chrome", "chrome", "chromium", "chromium-browser", "msedge"):
            w = shutil.which(n)
            if w:
                cands.append(w)
        for base in (os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", ""), os.environ.get("LOCALAPPDATA", "")):
            if base:
                cands += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"), os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def rendered_diff(cr, rows, browser):
    exe = find_browser(browser)
    if not exe:
        log("\nRendered diff skipped: no Chrome, Edge or Chromium found (use --browser PATH). Raw-HTML checks above still apply.")
        return
    sample = [r for r in rows if r.get("status") == 200 and r.get("title") is not None][:8]
    log(f"\nRendered DOM vs raw HTML ({len(sample)} page(s), browser: {os.path.basename(exe)}):")
    changed = 0
    for r in sample:
        try:
            out = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--virtual-time-budget=6000", "--dump-dom", r["url"]],
                                 capture_output=True, timeout=45).stdout
        except Exception as e:
            log(f"  {r['url']}: browser failed ({type(e).__name__})"); continue
        dom = parse(decode_bytes(out, "utf-8"))
        diffs = []
        if dom.title.strip() != r["title"].strip(): diffs.append(f"title '{r['title'][:30]}' -> '{dom.title[:30]}'")
        if (dom.canonical or "") != (r["canonical"] or "") and dom.canonical: diffs.append("canonical changes")
        if len(dom.h1) != r["h1_count"]: diffs.append(f"H1 count {r['h1_count']} -> {len(dom.h1)}")
        if len(dom.links) != r["raw_links"]: diffs.append(f"links {r['raw_links']} -> {len(dom.links)}")
        if r["words"] and abs(len(dom.words()) - r["words"]) > 0.2 * r["words"]: diffs.append(f"words {r['words']} -> {len(dom.words())}")
        elif not r["words"] and len(dom.words()): diffs.append(f"words 0 -> {len(dom.words())}")
        if len(dom.forms) != r["forms"]: diffs.append(f"forms {r['forms']} -> {len(dom.forms)} (added by JavaScript)" if len(dom.forms) > r["forms"] else f"forms {r['forms']} -> {len(dom.forms)}")
        if diffs:
            changed += 1; log(f"  {r['url']}: " + "; ".join(diffs))
    log(f"  {changed} of {len(sample)} page(s) differ. Content that exists only after JavaScript runs may not be seen by every crawler; the raw HTML is what basic crawlers get.")


def topic_check(rows):
    ok = [r for r in rows if r.get("status") == 200 and r.get("title") is not None]
    log("\nTopic check (possible hacked, injected or abused sections; candidates only, a human decides):")
    if len(ok) < 5:
        log("  too few pages to judge."); return
    toks = lambda r: {w for w in re.findall(r"[a-z]{4,}", (r["title"] + " " + r["h1"]).lower()) if w not in STOPW}
    freq = collections.Counter(t for r in ok for t in toks(r))
    main = {t for t, _ in freq.most_common(12)}
    home_lang = (ok[0].get("lang") or "")[:2]
    sections = collections.defaultdict(list)
    for r in ok:
        segs = [s for s in urllib.parse.urlparse(r["url"]).path.split("/") if s]
        sections["/" + segs[0] + "/" if len(segs) > 1 else "(top level)"].append(r)
    flagged = 0
    for sec, pages in sorted(sections.items()):
        if sec == "(top level)" or len(pages) < 3:
            continue
        reasons = []
        cover = sum(1 for r in pages if toks(r) & main) / len(pages)
        if cover < 0.2:
            reasons.append(f"only {cover:.0%} of its {len(pages)} pages share the site's main topic words ({', '.join(sorted(main)[:5])}...)")
        spam = [r for r in pages if SPAM_WORDS.search(r["title"] + " " + r["h1"] + " " + r["description"])]
        if spam:
            reasons.append(f"spam vocabulary in {len(spam)} title(s), for example '{spam[0]['title'][:50]}'")
        other = [r for r in pages if home_lang and r.get("lang") and r["lang"][:2] != home_lang]
        if len(other) >= 3:
            reasons.append(f"{len(other)} pages declare a different language than the home page ({other[0]['lang']} vs {home_lang})")
        nonlatin = [r for r in pages if r["title"] and sum(1 for c in r["title"] if ord(c) > 0x24F) / len(r["title"]) > 0.3]
        if len(nonlatin) >= 3:
            reasons.append(f"{len(nonlatin)} titles are mostly non-Latin text")
        if reasons:
            flagged += 1
            log(f"  CHECK {sec}: " + "; ".join(reasons))
    if not flagged:
        log("  no section stands out.")
    else:
        log("  If these were not published by the business, treat the site as possibly compromised: references/20, parasite SEO row (do not just delete pages first: keep evidence, find the entry point, then clean).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url"); ap.add_argument("--max", type=int, default=300); ap.add_argument("--out", default="crawl_out")
    ap.add_argument("--delay", type=float, default=0.5); ap.add_argument("--prospect", action="store_true")
    ap.add_argument("--include"); ap.add_argument("--exclude"); ap.add_argument("--extract"); ap.add_argument("--resume", action="store_true")
    ap.add_argument("--rendered", action="store_true"); ap.add_argument("--browser"); ap.add_argument("--topic-check", dest="topic", action="store_true")
    ap.add_argument("--max-per-pattern", dest="per_pattern", type=int, default=25)
    a = ap.parse_args()
    root = norm(a.url if a.url.startswith("http") else "https://" + a.url)
    if not urllib.parse.urlparse(root).path.endswith("/"):
        root = root.rstrip("/") + "/"
    host = norm_host(root)
    cap = min(a.max, 200) if a.prospect else a.max
    extract = {} if a.prospect or not a.extract else {}
    if a.extract and not a.prospect:
        for item in a.extract.split(","):
            item = item.strip()
            if item in PRESETS:
                extract[item] = PRESETS[item]
            elif "=" in item:
                n, rx = item.split("=", 1)
                try:
                    re.compile(rx)
                except re.error as e:
                    print(f"error: bad --extract pattern {n}: {e}", file=sys.stderr); return 2
                extract[n.strip()] = rx
            else:
                print(f"error: --extract item {item!r} is not a preset (phone, abn, licence) or name=REGEX", file=sys.stderr); return 2
    inc, exc = (re.compile(a.include) if a.include else None), (re.compile(a.exclude) if a.exclude else None)
    cr = Crawler(a)
    log(f"Crawling {root}" + ("  [prospect mode: 1 request a second or slower, 200 page cap, normal pages only]" if a.prospect else ""))
    rb = cr.get(urllib.parse.urljoin(root, "/robots.txt"))      # RFC 9309: follow redirects
    st0, rb = rb["status"], rb["body"]
    if st0 >= 500:
        print(f"error: robots.txt returned {st0}; under RFC 9309 that means do not crawl. Try again later.", file=sys.stderr); return 2
    robots_text = decode_bytes(rb, None) if st0 == 200 else ""
    groups = parse_robots(robots_text)
    sm_urls, sm_read, sm_idx, sm_problems = read_sitemaps(cr, root, robots_text, host)
    sm_keys = {key(u) for u in sm_urls}
    # state
    rows, links = [], []
    seen, qcount, traps, qvariants = set(), collections.Counter(), collections.Counter(), collections.defaultdict(set)
    csv_path, links_path = os.path.join(a.out, "crawl.csv"), os.path.join(a.out, "links.csv")
    if a.resume and os.path.exists(csv_path):
        with open(csv_path, encoding="utf-8", newline="") as f:
            rows = [{k: v for k, v in r.items()} for r in csv.DictReader(f)]
        for r in rows:
            seen.add(key(r["url"]))
            for k in ("redirect_hops", "words", "h1_count", "depth", "ms", "raw_links", "forms", "tel_links", "hreflang", "title_len", "desc_len", "imgs_no_alt", "jsonld_blocks"):
                if r.get(k, "") != "":
                    try: r[k] = int(float(r[k]))
                    except ValueError: pass
            r["noindex"] = r.get("noindex") in ("True", "true", True)
            r["status"] = int(r["status"]) if str(r.get("status", "")).isdigit() else r.get("status")
        if os.path.exists(links_path):
            with open(links_path, encoding="utf-8", newline="") as f:
                links = [tuple(r) for r in list(csv.reader(f))[1:]]
        log(f"Resuming: {len(rows)} URLs already crawled.")
    queue = collections.deque([(root, 0)])
    for u in sm_urls:
        if "?" not in u or not a.prospect:
            queue.append((u, 1))
    if a.resume:
        for s_, d_, _ in links:
            if key(d_) not in seen:
                queue.append((d_, 1))
    stopped_at_cap = False
    patterns = collections.Counter()

    def in_scope(u):
        return (not inc or inc.search(u)) and not (exc and exc.search(u))

    try:
        while queue:
            if len([r for r in rows]) >= cap:
                stopped_at_cap = True; break
            u, depth = queue.popleft()
            u = norm(u); k = key(u)
            if k in seen or not in_scope(u):
                continue
            if "?" in u and k not in sm_keys:
                qcount[pattern_of(u)] += 1; qvariants[urllib.parse.urlparse(u).path].add(urllib.parse.urlparse(u).query); continue
            if "?" in u and a.prospect:
                continue
            pat = pattern_of(u)
            if patterns[pat] >= a.per_pattern and k not in sm_keys:
                traps[pat] += 1; continue
            patterns[pat] += 1
            seen.add(k)
            ok, grp, rule = allowed(groups, cr.token, urllib.parse.urlparse(u).path or "/")
            if not ok:
                rows.append({"url": u, "status": "blocked_by_robots", "depth": depth}); continue
            resp = cr.get(u)
            src_row = None
            if resp["chain"]:
                final = resp["final"]
                src_row = {"url": u, "status": resp["chain"][0][0], "final_url": final, "depth": depth, "ms": resp["ms"],
                           "redirect_hops": len(resp["chain"]), "redirect_chain": " > ".join(f"{s} {x}" for s, x in resp["chain"]) + (" (LOOP)" if resp["loop"] else "")}
                fp = urllib.parse.urlparse(final)
                if (fp.path in ("", "/")) and urllib.parse.urlparse(u).path not in ("", "/") and norm_host(final) == host:
                    src_row["redirect_to_home"] = "yes"
                rows.append(src_row)
                if resp["loop"] or norm_host(final) != host or (key(final) in seen and key(final) != k) or not in_scope(final):
                    continue
                seen.add(key(final))
            else:
                final = u
            row, plinks, _ = analyse(final, final, resp, depth, extract)
            if row.get("status") != 200 and resp["chain"] and resp["status"] == 0:
                row["status"] = 0
            row["in_sitemap"] = "yes" if (key(final) in sm_keys or k in sm_keys) else ""
            rows.append(row)
            n = 0
            for l in plinks:
                h = l["href"].strip()
                if not h or h.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
                    continue
                d = norm(urllib.parse.urljoin(final, h))
                if not d.startswith("http"):
                    continue
                links.append((final, d, " ".join(l["text"].split())[:80]))
                if norm_host(d) == host:
                    n += 1
                    if key(d) not in seen and not urllib.parse.urlparse(d).path.lower().endswith(SKIP_EXT):
                        queue.append((d, depth + 1))
            row["internal_links_out"] = n
    except KeyboardInterrupt:
        log("Interrupted: saving what was crawled (use --resume to continue).")

    os.makedirs(a.out, exist_ok=True)
    cols = ["url", "status", "final_url", "redirect_hops", "redirect_chain", "redirect_to_home", "ms", "depth", "in_sitemap", "title", "title_len", "description", "desc_len",
            "h1_count", "h1", "canonical", "canonical_kind", "hreflang", "noindex", "soft_404", "lang", "words", "raw_links", "imgs_no_alt", "jsonld_blocks", "forms", "tel_links",
            "internal_links_out"] + [f"x_{n}" for n in extract]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(links_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["src", "dst", "anchor"]); w.writerows(links)
    if not any(r.get("status") == 200 and r.get("title") is not None for r in rows):
        print(f"error: no pages could be read, so there are no findings: {why_unread(rows, host)}", file=sys.stderr); return 2
    report(rows, links, host, sm_urls, sm_read, sm_idx, sm_problems, sm_keys, qcount, qvariants, traps, a, cap, stopped_at_cap, extract, groups)
    if a.rendered and not a.prospect:
        rendered_diff(cr, rows, a.browser)
    elif a.rendered:
        log("\nRendered diff is not run in prospect mode.")
    if a.topic:
        topic_check(rows)
    return 0


def why_unread(rows, host):
    """One plain reason nothing was read, from the first URL tried (the start page)."""
    if not rows:
        return "no address matched --include or --exclude."
    r = rows[0]
    if r.get("status") == "blocked_by_robots":
        return "robots.txt does not allow this crawler. Ask the site owner before going further."
    if "(LOOP)" in (r.get("redirect_chain") or ""):
        return f"{r['url']} redirects in a loop ({r['redirect_chain']})."
    if r.get("final_url") and norm_host(r["final_url"]) != host:
        return f"{r['url']} redirects to {r['final_url']}. If that is the right site, run this again with that address."
    last = next((x for x in rows if not x.get("redirect_hops")), r)
    if not last.get("status"):
        return f"no response from {last['url']}. Check the address and that the site is up."
    if last["status"] == 200:
        return f"{last['url']} is not an HTML page."
    return f"{last['url']} returned {last['status']}" + (". The site may be blocking automated visits: ask its owner or host to allow this crawler." if last["status"] in (401, 403, 429, 503) else ".")


def report(rows, links, host, sm_urls, sm_read, sm_idx, sm_problems, sm_keys, qcount, qvariants, traps, a, cap, stopped, extract, groups):
    html = [r for r in rows if r.get("status") == 200 and r.get("title") is not None]
    redirects = [r for r in rows if r.get("redirect_hops")]
    log(f"\nCrawled {len(rows)} URLs, {len(html)} HTML pages 200 OK" + (f"  (stopped at the page cap of {cap}; raise --max for more)" if stopped else ""))
    log(f"Sitemaps: {sm_read} file(s) read" + (f" ({sm_idx} index)" if sm_idx else "") + f", {len(sm_urls)} URL(s) listed on this host" + (". " + "; ".join(sm_problems) if sm_problems else ""))
    if not sm_urls:
        log("  No sitemap found or it was empty (robots.txt Sitemap: lines, /sitemap.xml and /sitemap_index.xml were tried).")
    unread = [r for r in rows if r.get("status") in (0, 401, 403, 429) or (isinstance(r.get("status"), int) and r["status"] >= 500)]
    if unread:
        log(f"WARNING: {len(unread)} of {len([r for r in rows if not r.get('redirect_hops')])} page(s) could not be read (blocked, or the server failed). The counts below leave them out.")
    # redirects
    chains = [r for r in redirects if r["redirect_hops"] >= 2]
    loops = [r for r in redirects if "(LOOP)" in r.get("redirect_chain", "")]
    log(f"Redirects: {len(redirects)} URL(s); chains of 2+ hops: {len(chains)}; loops: {len(loops)}")
    for r in chains[:8]:
        log(f"  chain: {r['url']}  ->  {r['redirect_chain']}")
    for r in loops[:5]:
        log(f"  loop: {r['url']}  ({r['redirect_chain']})")
    rth = [r for r in rows if r.get("redirect_to_home")]
    log(f"Redirect to the home page (often a lazy 404 fix): {len(rth)}")
    for r in rth[:5]: log("  ", r["url"])
    bad = [r for r in rows if r.get("status") not in (200, "blocked_by_robots") and not r.get("redirect_hops")]
    log(f"Non-200 (not redirects): {len(bad)}")
    for r in bad[:20]: log("  ", r["status"], r["url"])
    blocked = [r for r in rows if r.get("status") == "blocked_by_robots"]
    if blocked: log(f"Blocked by robots.txt (not fetched): {len(blocked)}")
    soft = [r for r in html if r.get("soft_404")]
    log(f"soft 404 (status 200 but the page says not found): {len(soft)}")
    for r in soft[:8]: log("  ", r["url"])
    # sitemap cross-checks
    bykey = {key(r["url"]): r for r in rows}
    if sm_urls:
        issues = []
        for u in sm_urls:
            r = bykey.get(key(u))
            if not r: continue
            if r.get("redirect_hops"): issues.append((u, f"redirects ({r['status']})"))
            elif r.get("status") not in (200, "blocked_by_robots"): issues.append((u, f"status {r['status']}"))
            elif r.get("noindex"): issues.append((u, "noindex"))
            elif r.get("canonical_kind") in ("other", "cross-host"): issues.append((u, f"canonical points elsewhere ({r['canonical']})"))
        log(f"In the sitemap but not indexable or not 200: {len(issues)}")
        for u, why in issues[:10]: log(f"   {u}  ({why})")
        miss = [r["url"] for r in html if key(r["url"]) not in sm_keys and not r.get("noindex") and r.get("canonical_kind") in ("self", "none")]
        log(f"Linked, indexable, but not in the sitemap: {len(miss)}")
        for u in miss[:8]: log("  ", u)
    # staging
    first = host.split(".")[0]
    stg = collections.Counter()
    for s, d, _ in links:
        h = urllib.parse.urlparse(d).netloc.lower().split(":")[0]
        if h.split(".")[0] in STAGING and "." in h and h != host:
            stg[(h, s)] += 1
    for r in html:
        if r.get("canonical") and urllib.parse.urlparse(r["canonical"]).netloc.lower().split(":")[0].split(".")[0] in STAGING and norm_host(r["canonical"]) != host:
            stg[(urllib.parse.urlparse(r["canonical"]).netloc, r["url"] + " (canonical)")] += 1
    log(f"staging or test hosts linked or canonicalised to: {len(stg)}")
    for (h, s), _ in list(stg.items())[:6]: log(f"   {s}  ->  {h}")
    if first in STAGING and any(not r.get("noindex") for r in html):
        log(f"   This crawl is of a host that looks like staging ('{first}.'): its pages are indexable. Add noindex or password protection.")
    # pagination
    pag = [r for r in html if re.search(r"/page/\d+/?$|[?&]paged?=\d+", r["url"]) and r.get("canonical_kind") in ("other",)]
    log(f"Paginated pages canonicalised to another URL (usually page 1; hides later pages' links): {len(pag)}")
    for r in pag[:5]: log("  ", r["url"], "->", r["canonical"])
    # templated metadata
    templ = []
    for r in html:
        d, t = (r.get("description") or "").strip(), (r.get("title") or "").strip()
        if d and ((t and d.lower().startswith(t.lower()[:max(10, len(t) - 2)]) and len(d) <= len(t) + 25) or STOCK_CTA.search(d)):
            templ.append(r["url"])
    log(f"Templated metadata (description repeats the title or is a stock call to action): {len(templ)}")
    for u in templ[:5]: log("  ", u)
    # query urls and traps
    if qcount:
        total = sum(qcount.values())
        log(f"Query-string URLs not crawled (reported only): {total} across {len(qvariants)} path(s)")
        for path, v in sorted(qvariants.items(), key=lambda x: -len(x[1]))[:3]:
            log(f"   {path}  {len(v)} variant(s)" + ("  PARAMETER EXPLOSION: block or canonicalise these" if len(v) > 10 else ""))
    if traps:
        log(f"Pattern cap hit (calendar, facet or archive trap?): {sum(traps.values())} URL(s) skipped")
        for p, n in traps.most_common(4): log(f"   {p}  ({n} more skipped)")
    # raw html warnings
    js = [r for r in html if r.get("words", 0) < 50 or r.get("raw_links", 0) == 0]
    log(f"Raw HTML under 50 words or with no links (may depend on JavaScript; try --rendered): {len(js)}")
    for r in js[:5]: log("  ", r["url"], f"({r['words']} words, {r['raw_links']} links)")
    # the existing summary
    for label, cond in [("Missing title", lambda r: not r["title"]), ("Missing meta description", lambda r: not r["description"]),
                        ("H1 count not 1", lambda r: r["h1_count"] != 1), ("Missing canonical", lambda r: not r["canonical"]),
                        ("Noindex pages (confirm intended)", lambda r: r["noindex"]), ("Thin (under 200 words)", lambda r: r["words"] < 200),
                        ("No tap-to-call link", lambda r: r["tel_links"] == 0)]:
        hits = [r["url"] for r in html if cond(r)]
        log(f"{label}: {len(hits)}")
        for h in hits[:8]: log("  ", h)
    for k in ("title", "description"):
        c = collections.Counter(r[k] for r in html if r.get(k)); d = [x for x, n in c.items() if n > 1]
        log(f"Duplicate {k}s: {len(d)}")
        for x in d[:5]: log("  ", x[:90])
    slow = sorted((r for r in html if r.get("ms")), key=lambda r: -r["ms"])[:3]
    if slow: log("Slowest responses (ms, from this computer): " + "; ".join(f"{r['ms']} {r['url']}" for r in slow))
    if extract:
        for n in extract:
            vals = sorted({v for r in html for v in (r.get(f'x_{n}') or "").split("; ") if v})
            log(f"Extracted {n}: {len(vals)} distinct value(s)" + (": " + ", ".join(vals[:8]) if vals else ""))
            if n in ("abn", "licence") and len(vals) > 1: log(f"   more than one {n} found: check the pages agree.")
    log("Title and description length are display guidelines, not ranking rules. Fix duplicates, blanks and intent mismatches first.")


if __name__ == "__main__":
    sys.exit(main())
