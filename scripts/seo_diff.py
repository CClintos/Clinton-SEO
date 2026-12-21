#!/usr/bin/env python3
"""Before and after comparison of SEO-critical page elements (drift check, 17 rules).
Usage: seo_diff.py snap URL_OR_FILE... [--out before.json] [--history DIR] [--perf perf.json]
       seo_diff.py diff before.json after.json
       seo_diff.py diff --history DIR          (compares the last two snapshots of each URL)
Run snap before a change and again after; diff shows exactly what moved. Accepts URLs or local .html files.
--perf adds the figures saved by performance_check.py --save, for the speed rules.
--allow-unclosed accepts HTML with no closing </html> tag (otherwise treated as a cut-off fetch).
A truncated or failed fetch is refused (exit 2) and nothing is written.
Severity: CRITICAL [HIGH] check today, WARNING [MED] check within a week, INFO [LOW] for awareness."""
import sys, os, json, hashlib, re, argparse, datetime, difflib, pathlib, urllib.request, urllib.error, urllib.parse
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


def snap(target, allow_unclosed=False):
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
    p = parse(body)
    xr = {k.lower(): v for k, v in hdr.items()}.get("x-robots-tag", "").lower()
    blocks = sorted(canon_json(b) for b in p.jsonld if b.strip())
    return dict(status=st, final_url=fin, title=p.title, description=p.meta.get("description", ""), h1=p.h1, h2_count=len(p.h2), h2=p.h2,
                canonical=absolute(p.canonical, fin), robots=", ".join(v for v in (p.meta.get("robots", ""), p.meta.get("googlebot", "")) if v),
                noindex_header=bool(re.search(r"\b(noindex|none)\b", xr)),
                og={k: v for k, v in p.meta.items() if k.startswith("og:")},
                words=len(p.words()), jsonld_types=sorted(set(re.findall(r'"@type"\s*:\s*"([^"]+)"', " ".join(p.jsonld)))),
                jsonld_count=len(blocks), jsonld_hash=hashlib.md5("\n".join(blocks).encode()).hexdigest()[:10] if blocks else "",
                links=len(p.links), tel_links=sum(1 for l in p.links if l["href"].startswith("tel:")),
                forms=len(p.forms), imgs_no_alt=sum(1 for i in p.imgs if not (i.get("alt") or "").strip()),
                body_hash=hashlib.md5(" ".join(p.words()).encode()).hexdigest()[:10])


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
