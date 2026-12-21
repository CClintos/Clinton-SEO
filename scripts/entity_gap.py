#!/usr/bin/env python3
"""Entities that top-ranking pages cover and the client page does not. An input to a page brief, nothing more.
Usage: entity_gap.py --page URL --competitor URL --competitor URL --competitor URL --client ABC [--out gap.csv]
       entity_gap.py --page URL --serps serps.csv --query "blocked drain sydney" --client ABC
Takes 3 to 5 public pages that rank for one query (serp_fetch.py makes serps.csv). Pages are fetched once each,
slowly, and only where robots.txt allows.

With GOOGLE_NL_API_KEY it calls Cloud Natural Language analyzeEntities (v1, which returns salience; v2 does not).
Without a key it falls back to a 2-word phrase comparison through content_overlap.py --ngrams: a weaker proxy.
Ledger: CLINTON_SEO_LEDGER. Test host: CLOUD_NL_BASE.
Pricing read on Google's page on 2026-12-22: 5,000 entity units free a month, then USD 1.00 per 1,000; one unit is
1,000 characters, each page rounded up. Billing must be on: set a USD 1 budget alert on the Cloud project first.
The list is not a set of keywords to stuff into the page. Cover what a reader needs, in the business's own words."""
import argparse, csv, math, os, pathlib, re, subprocess, sys, tempfile, time, urllib.parse
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import LedgerError, ledger_check, ledger_append, fetch, read_csv, pick, num, norm_host
from _robots import parse_robots, allowed
from dfs_client import base_url, api_json, safe_cell

SKIP_TYPES = {"NUMBER", "PRICE", "DATE", "ADDRESS", "PHONE_NUMBER"}
SKIP_TAGS = {"script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg", "template"}


class _Main(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = self.main = 0
        self.all, self.inside = [], []

    def handle_starttag(self, t, a):
        if t in SKIP_TAGS:
            self.skip += 1
        elif t in ("main", "article"):
            self.main += 1

    def handle_endtag(self, t):
        if t in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
        elif t in ("main", "article"):
            self.main = max(0, self.main - 1)

    def handle_data(self, d):
        d = " ".join(d.split())
        if d and not self.skip:
            self.all.append(d)
            if self.main:
                self.inside.append(d)


def main_text(html):
    p = _Main()
    p.feed(html)
    inside = " ".join(p.inside)
    return inside if len(inside) >= 200 else " ".join(p.all)


def get_page(url, delay):
    """Return (main text, "") or ("", reason)."""
    p = urllib.parse.urlparse(url)
    st, _, _, robots = fetch(f"{p.scheme}://{p.netloc}/robots.txt")
    if st >= 500:
        return "", "robots.txt server error"
    if st == 200 and not allowed(parse_robots(robots), "ClintonSEO-audit", p.path or "/")[0]:
        return "", "blocked by robots.txt"
    time.sleep(delay)
    st, _, _, body = fetch(url)
    if st != 200:
        return "", f"HTTP {st or 'no response'}"
    text = main_text(body)
    return (text, "") if text else ("", "no text in the raw HTML")


def analyse(base, key, text):
    st, js = api_json(base + "/v1/documents:analyzeEntities", {"X-Goog-Api-Key": key},
                      {"document": {"type": "PLAIN_TEXT", "content": text}, "encodingType": "UTF8"})
    if st != 200 or not isinstance(js, dict) or "entities" not in js:
        return st, None
    found = {}
    for e in js["entities"]:
        name = " ".join((e.get("name") or "").split())
        if name and e.get("type") not in SKIP_TYPES:
            old = found.get(name.lower())
            sal = float(e.get("salience") or 0) + (old[2] if old else 0)
            found[name.lower()] = (name, e.get("type", ""), sal)
    return st, found


def has(text, name):
    return re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I) is not None


def entity_gap(mine, mine_text, others, need):
    rows = []
    for k in set().union(*others):
        hits = [o[k] for o in others if k in o]
        if len(hits) >= need and k not in mine:
            rows.append((hits[0][0], hits[0][1], len(hits), sum(h[2] for h in hits) / len(hits), "yes" if has(mine_text, k) else "no"))
    return sorted(rows, key=lambda r: (-r[2], -r[3], r[0].lower()))


def ngram_gap(mine_text, texts, need):
    """Phrases repeated across competitor pages (content_overlap.py, top 15) that the client page does not use."""
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(texts):
            pathlib.Path(d, f"p{i}.html").write_text("<p>" + t.replace("&", "&amp;").replace("<", "&lt;") + "</p>", encoding="utf-8")
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content_overlap.py")
        out = subprocess.run([sys.executable, "-I", script, d, "--ngrams", "2", "--min-pages", str(need)],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120).stdout
    words = " " + " ".join(re.findall(r"[a-z0-9']+", mine_text.lower())) + " "
    return [(g, int(c)) for c, g in re.findall(r"(?m)^\s+(\d+) pages\s+(.+?)\s*$", out) if f" {g} " not in words]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--page", required=True); ap.add_argument("--competitor", action="append", default=[])
    ap.add_argument("--serps"); ap.add_argument("--query")
    ap.add_argument("--client", help="client code, not the client name"); ap.add_argument("--clients", type=int, default=0)
    ap.add_argument("--monthly-cap", dest="cap", type=int, default=5000); ap.add_argument("--max-chars", dest="max_chars", type=int, default=10000)
    ap.add_argument("--min-pages", dest="need", type=int, default=2); ap.add_argument("--out", default="entity_gap.csv")
    ap.add_argument("--delay", type=float, default=2.0)
    a = ap.parse_args()

    def fail(msg):
        print("error:", msg, file=sys.stderr); return 2

    try:
        urls = list(a.competitor)
        if a.serps:
            if not a.query:
                return fail("--serps needs --query")
            hits = sorted((num(pick(r, "rank", "position")), pick(r, "url", "link")) for r in read_csv(a.serps)
                          if pick(r, "keyword", "query").strip().lower() == a.query.strip().lower())
            urls += [u for _, u in hits if u and norm_host(u) != norm_host(a.page)]
        urls = list(dict.fromkeys(urls))[:5]
        if len(urls) < 3:
            return fail("need 3 to 5 competitor pages (--competitor URL, or --serps with --query)")
        mine_text, why = get_page(a.page, 0)
        if why:
            return fail(f"client page: {why}")
        texts = []
        for u in urls:
            t, why = get_page(u, a.delay)
            if why:
                print(f"skipped {u}: {why}")
            else:
                texts.append(t[:a.max_chars])
        if len(texts) < 2:
            return fail("fewer than 2 competitor pages could be read")
        need = min(max(1, a.need), len(texts))
        mine_cut = mine_text[:a.max_chars]
        key = os.environ.get("GOOGLE_NL_API_KEY")
        if not key:
            rows = ngram_gap(mine_text, texts, max(2, need))
            with open(a.out, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["phrase", "competitor_pages", "method"])
                w.writerows([safe_cell(g), c, "2-word phrases, weaker proxy"] for g, c in rows)
            print(f"WEAKER PROXY (no GOOGLE_NL_API_KEY): {len(rows)} repeated phrase(s) not on the client page, saved {a.out}")
        else:
            if not a.client:
                return fail("give --client CODE (it goes in the ledger)")
            docs = [mine_cut] + texts
            units = [max(1, math.ceil(len(t) / 1000)) for t in docs]
            ledger_check("cloud_nl", sum(units), client=a.client, clients=a.clients, caps={"cloud_nl": a.cap})
            base = base_url("CLOUD_NL_BASE", "https://language.googleapis.com")
            print(f"Cloud Natural Language: {sum(units)} unit(s) for {len(docs)} pages")
            found = []
            for t, n in zip(docs, units):
                st, ents = analyse(base, key, t)
                if st in (0, 200):
                    ledger_append("cloud_nl", a.client, n, 0.0)
                if ents is None:
                    return fail(f"Natural Language API: HTTP {st or 'no response'}")
                found.append(ents)
            rows = entity_gap(found[0], mine_text, found[1:], need)
            with open(a.out, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["entity", "type", "competitor_pages", "avg_salience", "words_on_client_page"])
                w.writerows([safe_cell(r[0]), r[1], r[2], f"{r[3]:.3f}", r[4]] for r in rows)
            print(f"{len(rows)} entities on {need}+ competitor pages but not detected on the client page, saved {a.out}")
            for r in rows[:15]:
                print(f"  {r[0][:40]:40} {r[2]} pages  salience {r[3]:.3f}" + ("  (words already on the page)" if r[4] == "yes" else ""))
        print("Brief input only. Add a topic where a reader needs it; never stuff names into the page.")
        return 0
    except (LedgerError, OSError, ValueError, csv.Error, subprocess.SubprocessError) as e:
        return fail(e)


if __name__ == "__main__":
    sys.exit(main())
