#!/usr/bin/env python3
"""Check that links to a client still exist, with their anchor text and rel values.
Usage: link_verify.py --target example.com.au PAGE_URL [PAGE_URL ...]
       link_verify.py --target example.com.au --list pages.csv [--out results.csv] [--delay 1]
--target is a domain (any page on it, subdomains included) or a full URL (that page only).
--list is a text file of URLs, or a CSV with a url, source_url or page column.
One request a second per domain at most. Reads the raw HTML only, so a link added by JavaScript shows as
missing: check those by hand. A page that will not load is "unreachable", which is not the same as removed.
Exit 0 all links found, 1 any missing or unreachable, 2 unusable input."""
import sys, os, csv, time, argparse, urllib.parse
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, read_text_any, norm_host, pick

LOCAL = ("127.0.0.1", "localhost", "::1")


class Anchors(HTMLParser):
    """Collect every <a href> with its text (or image alt), rel values and the page meta robots."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.robots, self.base, self.text = [], "", "", []
        self._a, self._skip = None, 0

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in ("script", "style"):
            self._skip += 1
        elif tag == "a" and a.get("href"):
            self._a = {"href": a["href"].strip(), "anchor": "", "rel": a.get("rel", "").lower().split()}
            self.links.append(self._a)
        elif tag == "img" and self._a is not None:
            self._a["anchor"] += " " + a.get("alt", "")
        elif tag == "meta" and a.get("name", "").lower() == "robots":
            self.robots = a.get("content", "").lower()
        elif tag == "base" and a.get("href"):
            self.base = a["href"]

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        elif tag == "a":
            self._a = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._a is not None:
            self._a["anchor"] += data


def matches(href, target):
    """True if the absolute URL href points at the target domain or URL."""
    h = urllib.parse.urlparse(href)
    if h.scheme not in ("http", "https"):
        return False
    if "://" in target:
        t = urllib.parse.urlparse(target)
        return norm_host(href) == norm_host(target) and (h.path.rstrip("/") or "") == (t.path.rstrip("/") or "")
    want = target.lower().strip("/")
    want = want[4:] if want.startswith("www.") else want
    host = norm_host(href)
    return host == want or host.endswith("." + want)


class Throttle:
    """At least `delay` seconds between requests to the same host (never under 1 s for real hosts)."""
    def __init__(self, delay):
        self.delay, self.last = delay, {}

    def wait(self, url):
        p = urllib.parse.urlparse(url)
        delay = self.delay if p.hostname in LOCAL else max(1.0, self.delay)
        gap = self.last.get(p.netloc, 0) + delay - time.time()
        if gap > 0:
            time.sleep(gap)
        self.last[p.netloc] = time.time()


def inspect(url, target, throttle):
    """Return (state, http_status, links_to_target, parser). state: found, missing or unreachable."""
    throttle.wait(url)
    status, final, _, body = fetch(url)
    if status != 200:
        return "unreachable", status, [], None
    p = Anchors(); p.feed(body)
    base = urllib.parse.urljoin(final, p.base) if p.base else final
    found = []
    for a in p.links:
        href = urllib.parse.urljoin(base, a["href"])
        if matches(href, target):
            found.append({"href": href, "anchor": " ".join(a["anchor"].split()), "rel": a["rel"]})
    return ("found" if found else "missing"), status, found, p


def read_urls(path):
    lines = [l.strip() for l in read_text_any(path).splitlines() if l.strip() and not l.startswith("#")]
    if lines and lines[0].lower().startswith(("http://", "https://")):
        return lines
    rows = list(csv.DictReader(lines))
    return [u for u in (pick(r, "url", "source_url", "page", "source url").strip() for r in rows) if u]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*"); ap.add_argument("--target", required=True); ap.add_argument("--list")
    ap.add_argument("--out"); ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args()
    try:
        urls = a.urls + (read_urls(a.list) if a.list else [])
    except OSError as e:
        print("error:", e, file=sys.stderr); return 2
    if not urls:
        print("error: no page URLs given", file=sys.stderr); return 2
    throttle, rows, bad = Throttle(a.delay), [], 0
    for u in urls:
        state, st, links, p = inspect(u, a.target, throttle)
        if state != "found":
            bad += 1
            note = f"HTTP {st or 'no response'}" if state == "unreachable" else "no link in the raw HTML"
            print(f"{state.upper():11} {u}  ({note})")
            rows.append(dict(page=u, state=state, http=st, href="", anchor="", rel="", follow=""))
            continue
        page_nofollow = "nofollow" in p.robots or "none" in p.robots
        for l in links:
            flags = [r for r in l["rel"] if r in ("nofollow", "ugc", "sponsored")]
            follow = "no" if flags or page_nofollow else "yes"
            print(f"FOUND       {u}  -> {l['href']}  anchor={l['anchor']!r}  rel={' '.join(l['rel']) or '-'}  follow={follow}"
                  + ("  (page meta robots nofollow)" if page_nofollow else ""))
            rows.append(dict(page=u, state="found", http=st, href=l["href"], anchor=l["anchor"], rel=" ".join(l["rel"]), follow=follow))
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["page", "state", "http", "href", "anchor", "rel", "follow"]); w.writeheader(); w.writerows(rows)
    print(f"{len(urls)} page(s): {len(urls) - bad} with a link, {bad} missing or unreachable.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
