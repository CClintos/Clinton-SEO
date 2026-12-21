#!/usr/bin/env python3
"""Check hreflang annotations. Usage:
hreflang_check.py URL [URL ...] [--sitemap FILE_OR_URL] [--max 100] [--delay 0.5]

Starts at the given URLs and sitemap entries and follows every alternate. Reads HTML link tags,
HTTP Link headers and sitemap xhtml:link entries. Reports: invalid codes (ISO 639-1, optional
ISO 15924 script, optional ISO 3166-1 region, x-default), relative URLs, missing self or return
links, targets that are not canonical 200 pages, and methods that disagree.
Raw HTML only (no JavaScript). Exit 1 if errors, 0 if none, 2 on bad usage.
"""
import argparse, re, sys, time, urllib.parse
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import decode_bytes, fetch_bytes, read_text_any  # noqa: E402

LANGS = set("""aa ab ae af ak am an ar as av ay az ba be bg bh bi bm bn bo br bs ca ce ch co cr cs cu cv cy da de dv dz
ee el en eo es et eu fa ff fi fj fo fr fy ga gd gl gn gu gv ha he hi ho hr ht hu hy hz ia id ie ig ii ik io is it iu ja
jv ka kg ki kj kk kl km kn ko kr ks ku kv kw ky la lb lg li ln lo lt lu lv mg mh mi mk ml mn mr ms mt my na nb nd ne ng
nl nn no nr nv ny oc oj om or os pa pi pl ps pt qu rm rn ro ru rw sa sc sd se sg si sk sl sm sn so sq sr ss st su sv sw
ta te tg th ti tk tl tn to tr ts tt tw ty ug uk ur uz ve vi vo wa wo xh yi yo za zh zu""".split())
REGIONS = set("""AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV
BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM
FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM
JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR
MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS
RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ
UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW""".split())
CODE_RE = re.compile(r"^([a-z]{2})(?:-([a-z]{4}))?(?:-([a-z]{2}))?$", re.I)
XHTML = "{http://www.w3.org/1999/xhtml}link"


def code_error(code):
    if code.lower() == "x-default":
        return ""
    m = CODE_RE.match(code)
    if not m:
        return "not language[-Script][-REGION] or x-default"
    lang, _, region = m.groups()
    if lang.lower() not in LANGS:
        return f"'{lang}' is not an ISO 639-1 language code"
    if region and region.upper() not in REGIONS:
        hint = " (use GB)" if region.upper() == "UK" else ""
        return f"'{region}' is not an ISO 3166-1 alpha-2 region{hint}"
    return ""


class Head(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.alts, s.body_alts, s.canonical, s.noindex, s.in_body = [], 0, "", False, False

    def handle_starttag(s, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        rel = a.get("rel", "").lower().split()
        if tag == "body":
            s.in_body = True
        elif tag == "link" and "alternate" in rel and a.get("hreflang"):
            if s.in_body:
                s.body_alts += 1
            else:
                s.alts.append((a["hreflang"].strip(), a.get("href", "").strip()))
        elif tag == "link" and "canonical" in rel:
            s.canonical = a.get("href", "").strip()
        elif tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            s.noindex = s.noindex or "noindex" in a.get("content", "").lower()


def link_header(value):
    """(alternates, canonical) from an HTTP Link header."""
    alts, canon = [], ""
    for url, params in re.findall(r"<([^>]*)>\s*((?:;[^,<]*)*)", value or ""):
        p = {k.lower(): v.strip().strip('"') for k, v in re.findall(r";\s*([\w-]+)\s*=\s*(\"[^\"]*\"|[^;,]*)", params)}
        rel = p.get("rel", "").lower().split()
        if "alternate" in rel and p.get("hreflang"):
            alts.append((p["hreflang"], url.strip()))
        elif "canonical" in rel:
            canon = url.strip()
    return alts, canon


def read_sitemap(src, seen=None, depth=0):
    """{loc: [(code, href)]} from a sitemap file or URL, following sitemap indexes."""
    seen = set() if seen is None else seen
    if src in seen or depth > 3:
        return {}
    seen.add(src)
    if src.startswith(("http://", "https://")):
        status, body = fetch_bytes(src)
        if status != 200:
            raise ValueError(f"sitemap {src} returned {status}")
        text = decode_bytes(body)
    else:
        text = read_text_any(src)
    root = ET.fromstring(text.lstrip("\ufeff \r\n\t"))
    out = {}
    if root.tag.endswith("sitemapindex"):
        for loc in root.iter():
            if loc.tag.endswith("}loc") or loc.tag == "loc":
                out.update(read_sitemap((loc.text or "").strip(), seen, depth + 1))
        return out
    for url in root:
        loc = next(((c.text or "").strip() for c in url if c.tag.split("}")[-1] == "loc"), "")
        if loc:
            out[loc] = [(c.get("hreflang", "").strip(), c.get("href", "").strip())
                        for c in url if c.tag == XHTML and c.get("hreflang")]
    return out


def load(url):
    """Fetch one URL without following redirects: status, per-method alternates, canonical, noindex."""
    status, body, headers = fetch_bytes(url, follow=False, headers=True)
    h = {k.lower(): v for k, v in headers.items()}
    page = Head()
    if status == 200 and "html" in h.get("content-type", "html").lower():
        page.feed(decode_bytes(body))
    hdr_alts, hdr_canon = link_header(h.get("link", ""))
    return {"status": status, "html": page.alts, "header": hdr_alts, "body_alts": page.body_alts,
            "canonical": page.canonical or hdr_canon,
            "noindex": page.noindex or "noindex" in h.get("x-robots-tag", "").lower()}


def same(a, b):
    def norm(u):
        p = urllib.parse.urlsplit(u)
        return (p.scheme.lower(), p.netloc.lower(), p.path or "/", p.query)
    return norm(a) == norm(b)


def check(starts, sitemap, limit, delay):
    errors, warnings, pages = [], [], {}
    queue = list(dict.fromkeys(list(starts) + list(sitemap)))
    queued = set(queue)
    while queue and len(pages) < limit:
        url = queue.pop(0)
        page = load(url)
        page["sitemap"] = sitemap.get(url, [])
        pages[url] = page
        for method in ("html", "header", "sitemap"):
            for code, href in page[method]:
                if href.startswith(("http://", "https://")) and href not in queued:
                    queued.add(href)
                    queue.append(href)
        if delay:
            time.sleep(delay)
    if queue:
        warnings.append(f"stopped at --max {limit}; {len(queue)} URL(s) not checked")

    sets = {}  # url -> {code.lower(): href} merged across methods
    for url, page in pages.items():
        methods = {}
        for method in ("html", "header", "sitemap"):
            m = {}
            for code, href in page[method]:
                why = code_error(code)
                if why:
                    errors.append(f"{url}: invalid code '{code}' in {method}: {why}")
                if not href.startswith(("http://", "https://")):
                    errors.append(f"{url}: {method} '{code}' is not a full URL: {href or '(empty)'}")
                    continue
                if code.lower() in m and not same(m[code.lower()], href):
                    errors.append(f"{url}: {method} lists '{code}' twice with different URLs")
                m[code.lower()] = href
            if m:
                methods[method] = m
        names = list(methods)
        for other in names[1:]:
            a, b = methods[names[0]], methods[other]
            diff = sorted(c for c in set(a) | set(b) if c not in a or c not in b or not same(a[c], b[c]))
            if diff:
                errors.append(f"{url}: conflict between {names[0]} and {other} for: {', '.join(diff)}")
        merged = {}
        for m in methods.values():
            for c, href in m.items():
                merged.setdefault(c, set()).add(href)
        sets[url] = merged
        if page["body_alts"]:
            warnings.append(f"{url}: {page['body_alts']} hreflang link(s) outside <head> are ignored")

    targets = set()
    for url, merged in sets.items():
        if not merged:
            continue
        hrefs = set().union(*merged.values())
        targets |= hrefs
        if not any(same(url, h) for h in hrefs):
            errors.append(f"{url}: missing self-reference")
        if "x-default" not in merged:
            warnings.append(f"{url}: no x-default")
        for href in sorted(hrefs):
            if same(url, href) or href not in pages or pages[href]["status"] != 200:
                continue
            back = set().union(*sets[href].values()) if sets[href] else set()
            if not any(same(url, b) for b in back):
                errors.append(f"{url}: missing return link from {href}")
    for href in sorted(targets):
        page = pages.get(href)
        if not page:
            continue
        if page["status"] != 200:
            errors.append(f"{href}: hreflang target returns {page['status'] or 'no response'}, not 200")
        elif page["noindex"]:
            errors.append(f"{href}: hreflang target is noindex")
        elif page["canonical"] and not same(urllib.parse.urljoin(href, page["canonical"]), href):
            errors.append(f"{href}: hreflang target canonicalises to {page['canonical']}")
    for url in starts:
        if url in pages and pages[url]["status"] != 200 and url not in targets:
            errors.append(f"{url}: returns {pages[url]['status'] or 'no response'}")
    return pages, sum(1 for s in sets.values() if s), errors, warnings


def main():
    ap = argparse.ArgumentParser(description="Check hreflang annotations.", usage=__doc__)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--sitemap")
    ap.add_argument("--max", type=int, default=100)
    ap.add_argument("--delay", type=float, default=0.5)
    args = ap.parse_args()
    if not args.urls and not args.sitemap:
        ap.error("give at least one URL or --sitemap")
    try:
        sitemap = read_sitemap(args.sitemap) if args.sitemap else {}
    except (OSError, ValueError, ET.ParseError) as e:
        print(f"Cannot read sitemap: {e}")
        return 2
    pages, annotated, errors, warnings = check(args.urls, sitemap, args.max, args.delay)
    errors, warnings = list(dict.fromkeys(errors)), list(dict.fromkeys(warnings))
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    print(f"Checked {len(pages)} URL(s), {annotated} with hreflang: {len(errors)} error(s), {len(warnings)} warning(s)")
    if not annotated:
        print("No hreflang found. That is fine for a single-market site (references/29).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
