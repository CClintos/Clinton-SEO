#!/usr/bin/env python3
"""Propose 301 redirects from old URLs to new ones, for the owner to approve. Usage:
redirect_map.py --old SOURCE [--old SOURCE ...] --new SOURCE [--host example.com.au]
                [--out redirect_map.csv] [--htaccess redirects.htaccess] [--rules rules.csv]
redirect_map.py --from-map redirect_map.csv --htaccess redirects.htaccess [--rules rules.csv]

SOURCE is a crawl.csv from crawl_audit.py, a CSV with a url, page, "Top pages" or original column (GSC
export, wayback_urls.py), a text file with one URL per line, or a folder of saved .html files. Columns
title and content_hash are used when present; a folder gives both.

Match order: same path (no redirect needed), same content, same slug, then similar slug and title. An old
URL is never sent to the home page just because nothing else fits: it is left for manual review. Old URLs
with a query string are always left for review.

The CSV has an "approved" column. Review it, put yes against the rows to use, then run --from-map so only
those go into .htaccess. Without --from-map the file holds proposals for confident matches and says so.
Back up .htaccess, paste the lines above the CMS rules, then run redirect_check.py BASE rules.csv."""
import sys, csv, re, argparse, hashlib, difflib, html, pathlib, urllib.parse, collections
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import read_text_any, norm_host, pick  # noqa: E402

ASSETS = (".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".woff", ".woff2", ".ttf", ".map")
HOME = {"/", "/index.html", "/index.htm", "/index.php"}
FIELDS = ["old_url", "new_url", "method", "score", "action", "approved", "note"]


def path_query(url, host):
    """'/path?query' for a URL or path, or None when it belongs to another host or is unusable."""
    url = url.strip()
    if not url or any(ord(c) < 32 for c in url):
        return None
    if "://" in url:
        p = urllib.parse.urlsplit(url)
        if p.scheme not in ("http", "https") or (host and norm_host(url).split(":")[0] != host):
            return None
    else:
        p = urllib.parse.urlsplit("/" + url.lstrip("/"))
    path = p.path or "/"
    return path + ("?" + p.query if p.query else "")


def load(source, host=""):
    """{path: {"title": str, "hash": str, "status": str}}"""
    out = {}
    src = pathlib.Path(source)

    def add(url, title="", digest="", status=""):
        k = path_query(url, host)
        if k is None or k.split("?")[0].lower().endswith(ASSETS):
            return
        cur = out.setdefault(k, {"title": "", "hash": "", "status": ""})
        for name, v in (("title", title), ("hash", digest), ("status", status)):
            cur[name] = cur[name] or v

    if src.is_dir():
        for f in sorted(src.rglob("*.htm*")):
            raw = read_text_any(f)
            m = re.search(r"(?is)<title[^>]*>(.*?)</title>", raw)
            text = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>|<head\b.*?</head>|<[^>]+>", " ", raw)
            text = " ".join(html.unescape(text).lower().split())
            rel = f.relative_to(src).as_posix()
            rel = rel[:-len("index.html")] if rel == "index.html" or rel.endswith("/index.html") else rel
            add("/" + rel, " ".join(html.unescape(m.group(1)).split()) if m else "",
                hashlib.sha256(text.encode()).hexdigest() if len(text) > 100 else "", "200")
    elif src.suffix.lower() == ".csv":
        with open(src, newline="", encoding="utf-8-sig", errors="replace") as f:
            for r in csv.DictReader(f):
                add(pick(r, "url", "page", "top pages", "original", "address", "old_url"), pick(r, "title"),
                    pick(r, "content_hash", "hash"), str(pick(r, "status", "statuscode")))
    else:
        for line in read_text_any(src).splitlines():
            if not line.startswith("#"):
                add(line)
    return out


def slug(path):
    seg = urllib.parse.unquote(path.split("?")[0]).rstrip("/").rsplit("/", 1)[-1].lower()
    return re.sub(r"\.(html?|php|aspx?)$", "", seg)


def title_core(t):
    return re.split(r"\s+[|\u2013\u2014-]\s+", t.lower())[0].strip()


def similarity(old, o, new, n):
    """0 to 1 from slug text, slug words and title."""
    a, b = slug(old), slug(new)
    wa, wb = set(re.findall(r"[a-z0-9]+", a)), set(re.findall(r"[a-z0-9]+", b))
    words = len(wa & wb) / len(wa | wb) if wa | wb else 0.0
    s = max(difflib.SequenceMatcher(None, a, b).ratio(), words) if wa and wb else 0.0
    ta, tb = title_core(o["title"]), title_core(n["title"])
    if ta and tb:
        t = difflib.SequenceMatcher(None, ta, tb).ratio()
        s = max(t, (s + t) / 2)
    elif ta:
        s = max(s, difflib.SequenceMatcher(None, re.sub(r"[^a-z0-9]+", " ", ta), " ".join(wb)).ratio() * 0.9)
    return s


def match(old, new):
    """Rows for every old path. new pages that do not return 200 are never targets."""
    targets = {p: v for p, v in new.items() if v["status"] in ("", "200") and "?" not in p}
    norm = {p.rstrip("/") or "/": p for p in targets}
    rows = []
    for path, o in sorted(old.items()):
        row = {"old_url": path, "new_url": "", "method": "", "score": "", "action": "review", "approved": "", "note": ""}
        rows.append(row)
        base, _, query = path.partition("?")
        if query:
            row["note"] = "query string: decide by hand"; continue
        if path in targets:
            row.update(new_url=path, method="same path", score="1.00", action="keep"); continue
        if base.rstrip("/") in norm or (not base.rstrip("/") and "/" in norm):
            row.update(new_url=norm[base.rstrip("/") or "/"], method="same path", score="1.00", action="redirect", note="trailing slash differs"); continue
        if base.lower() in HOME and "/" in targets:
            row.update(new_url="/", method="home page file", score="1.00", action="redirect"); continue
        pool = {p: v for p, v in targets.items() if p not in HOME}
        same_hash = [p for p, v in pool.items() if o["hash"] and v["hash"] == o["hash"]]
        same_slug = [p for p in pool if slug(path) and slug(p) == slug(path)]
        for found, method in ((same_hash, "same content"), (same_slug, "same slug")):
            if len(found) == 1:
                row.update(new_url=found[0], method=method, score="1.00", action="redirect"); break
            if found:
                row["note"] = f"{method} on more than one page: " + " ".join(found[:3]); break
        if row["action"] == "redirect" or row["note"]:
            continue
        ranked = sorted(((similarity(path, o, p, v), p) for p, v in pool.items()), reverse=True)[:2]
        if ranked and ranked[0][0] >= 0.75 and (len(ranked) == 1 or ranked[0][0] - ranked[1][0] >= 0.05):
            row.update(new_url=ranked[0][1], method="similar", score=f"{ranked[0][0]:.2f}", action="redirect", note="check this one")
        elif ranked and ranked[0][0] >= 0.5:
            row.update(score=f"{ranked[0][0]:.2f}", note="closest guess (not applied): " + ranked[0][1])
        else:
            row["note"] = "no match: map by hand, or let it return 404 or 410"
    return rows


def enc(path):
    """Percent-encode a target so it cannot break a config line or act as a back-reference."""
    return urllib.parse.quote(path, safe="/%?=&#-._~+,;:@!'()*")


def rule_lines(rows):
    """(old, new) pairs and their .htaccess lines. Skips query strings, odd characters and self-redirects."""
    pairs, lines = [], []
    for r in rows:
        old, new = r["old_url"], r["new_url"]
        if not old.startswith("/") or not new.startswith("/") or "?" in old or old == new:
            continue
        plain = urllib.parse.unquote(old)
        if any(ord(c) < 32 or c == '"' for c in plain + new):
            continue
        core = plain.rstrip("/")
        pattern = "^" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", core) + ("/?$" if core else "/$")
        if re.match(pattern, urllib.parse.unquote(new)):
            pattern = "^" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", plain) + "$"   # slash-only change: no loop
        pairs.append((old, enc(new)))
        lines.append(f'RedirectMatch 301 "{pattern}" "{enc(new)}"')
    return pairs, lines


def write_outputs(rows, approved_only, htaccess, rules):
    pairs, lines = rule_lines(rows)
    if htaccess:
        head = "# Approved redirects" if approved_only else "# PROPOSED redirects, not yet approved by the owner: check redirect_map.csv first"
        pathlib.Path(htaccess).write_text(head + "\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {htaccess} ({len(lines)} rule(s))")
    if rules:
        with open(rules, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["old_path", "new_path"]); w.writerows(pairs)
        print(f"wrote {rules}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Redirect map proposals.")
    ap.add_argument("--old", action="append", default=[]); ap.add_argument("--new", action="append", default=[])
    ap.add_argument("--host", default=""); ap.add_argument("--out", default="redirect_map.csv")
    ap.add_argument("--htaccess"); ap.add_argument("--rules"); ap.add_argument("--from-map", dest="from_map")
    a = ap.parse_args(argv)
    host = norm_host("//" + a.host.split("://")[-1]).split(":")[0] if a.host else ""
    try:
        if a.from_map:
            with open(a.from_map, newline="", encoding="utf-8-sig") as f:
                rows = [r for r in csv.DictReader(f) if (r.get("approved") or "").strip().lower() in ("yes", "y")]
            print(f"{len(rows)} approved row(s)")
            write_outputs(rows, True, a.htaccess, a.rules)
            return 0
        if not a.old or not a.new:
            ap.error("--old and --new are needed (or --from-map)")
        old, new = {}, {}
        for store, sources in ((old, a.old), (new, a.new)):
            for s in sources:
                for k, v in load(s, host).items():
                    cur = store.setdefault(k, v)
                    for name in v:
                        cur[name] = cur[name] or v[name]
    except OSError as e:
        print("error:", e, file=sys.stderr); return 2
    if not old or not new:
        print(f"error: no usable URLs in the {'old' if not old else 'new'} sources (check --host)", file=sys.stderr); return 2
    rows = match(old, new)
    many = collections.Counter(r["new_url"] for r in rows if r["action"] == "redirect")
    for r in rows:
        if r["action"] == "redirect" and many[r["new_url"]] > 5:
            r["note"] = (r["note"] + "; " if r["note"] else "") + f"{many[r['new_url']]} old URLs share this target: confirm each is relevant"
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader()
        w.writerows({k: ("'" + v if v and v[0] in "=+-@" else v) for k, v in r.items()} for r in rows)
    c = collections.Counter(r["action"] for r in rows)
    print(f"{len(rows)} old URL(s): {c['keep']} unchanged, {c['redirect']} proposed redirect(s), {c['review']} for manual review. Wrote {a.out}")
    for r in [r for r in rows if r["action"] == "review"][:20]:
        print(f"  REVIEW {r['old_url']}  ({r['note']})")
    if not host:
        print("note: no --host given, so URLs from any host were accepted")
    write_outputs([r for r in rows if r["action"] == "redirect"], False, a.htaccess, a.rules)
    return 0


if __name__ == "__main__":
    sys.exit(main())
