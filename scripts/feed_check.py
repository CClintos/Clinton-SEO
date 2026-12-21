#!/usr/bin/env python3
"""Check a Merchant Center product feed (CSV, TSV or XML, file or URL). Usage:
feed_check.py FEED [--check-pages] [--max-pages 50] [--delay 0.5] [--currency AUD]

Checks required attributes, duplicate ids, availability values, price format, GTIN check digits and
missing GTINs. With --check-pages it fetches each product link and compares price and availability with
the page's JSON-LD (or product:price:amount meta). Raw HTML only (no JavaScript). Run it only on the
client's own site. Exit 1 if errors, 0 if none, 2 if the feed cannot be read.
"""
import argparse, csv, io, json, re, sys, time
import xml.etree.ElementTree as ET

import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import decode_bytes, fetch, fetch_bytes, parse, read_text_any  # noqa: E402

REQUIRED = ("id", "title", "description", "link", "image_link", "availability", "price")
AVAILABILITY = ("in_stock", "out_of_stock", "preorder", "backorder")
PRICE_RE = re.compile(r"^(\d[\d,]*(?:\.\d+)?)\s*([A-Z]{3})$")


def key(name):
    """'g:image_link', '{ns}image_link' and 'image link' all become 'image_link'."""
    return re.sub(r"\s+", "_", name.split("}")[-1].split(":")[-1].strip().lower())


def read_feed(src):
    if src.startswith(("http://", "https://")):
        status, body = fetch_bytes(src)
        if status != 200:
            raise ValueError(f"feed returned {status}")
        text = decode_bytes(body)
    else:
        text = read_text_any(src)
    text = text.lstrip("\ufeff \r\n\t")
    rows = []
    if text.startswith("<"):
        for item in ET.fromstring(text).iter():
            if item.tag.split("}")[-1] not in ("item", "entry"):
                continue
            row = {}
            for child in item:
                value = (child.text or "").strip() or child.get("href", "")
                row.setdefault(key(child.tag), value)
            rows.append(row)
    else:
        first = text.split("\n", 1)[0]
        delim = "\t" if "\t" in first else ","
        for r in csv.DictReader(io.StringIO(text, newline=""), delimiter=delim):
            rows.append({key(k): (v or "").strip() for k, v in r.items() if k})
    if not rows:
        raise ValueError("no products found in the feed")
    return rows


def gtin_error(gtin):
    g = re.sub(r"[\s-]", "", gtin)
    if not g.isdigit() or len(g) not in (8, 12, 13, 14):
        return "must be 8, 12, 13 or 14 digits"
    total = sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(g[:-1])))
    if (10 - total % 10) % 10 != int(g[-1]):
        return "wrong check digit"
    if len(g) > 8 and g.zfill(14)[1:].startswith(("02", "04", "05", "2", "98", "99")):
        return "restricted or coupon prefix"
    return ""


def money(value):
    m = PRICE_RE.match(value.strip())
    return (float(m.group(1).replace(",", "")), m.group(2)) if m else None


def check_feed(rows, currency):
    errors, warnings, seen = [], [], set()
    for n, r in enumerate(rows, 1):
        pid = r.get("id") or f"row {n}"
        missing = [f for f in REQUIRED if not r.get(f) and not (f in ("title", "description") and r.get("structured_" + f))]
        if missing:
            errors.append(f"{pid}: missing {', '.join(missing)}")
        if r.get("id") in seen:
            errors.append(f"{pid}: duplicate id")
        seen.add(r.get("id"))
        av = r.get("availability", "")
        if av and av not in AVAILABILITY:
            errors.append(f"{pid}: availability '{av}' is not one of {', '.join(AVAILABILITY)}")
        if av in ("preorder", "backorder") and not r.get("availability_date"):
            errors.append(f"{pid}: {av} needs availability_date")
        for field in ("price", "sale_price"):
            if not r.get(field):
                continue
            parsed = money(r[field])
            if not parsed:
                errors.append(f"{pid}: {field} '{r[field]}' should look like 12.50 {currency}")
            elif parsed[0] <= 0:
                errors.append(f"{pid}: {field} is zero")
            elif parsed[1] != currency:
                warnings.append(f"{pid}: {field} currency is {parsed[1]}, expected {currency}")
        if r.get("gtin"):
            for g in r["gtin"].split(","):
                why = gtin_error(g)
                if why:
                    errors.append(f"{pid}: GTIN {g.strip()}: {why}")
        elif r.get("identifier_exists", "").lower() not in ("no", "false"):
            extra = "" if r.get("mpn") and r.get("brand") else " (and no brand plus MPN)"
            warnings.append(f"{pid}: missing GTIN{extra}; add the maker's GTIN if it has one, never invent one")
        if not r.get("brand") and r.get("identifier_exists", "").lower() not in ("no", "false"):
            warnings.append(f"{pid}: missing brand (needed for most new products)")
    return errors, warnings


def page_offers(html):
    """[(price or None, availability or '')] from JSON-LD offers, else the product price meta tag."""
    page, offers = parse(html), []

    def walk(node):
        if isinstance(node, list):
            for x in node:
                walk(x)
        elif isinstance(node, dict):
            types = node.get("@type")
            types = types if isinstance(types, list) else [types]
            if "Offer" in types or "AggregateOffer" in types:
                spec = node.get("priceSpecification")
                spec = spec[0] if isinstance(spec, list) and spec else spec
                price = node.get("price", spec.get("price") if isinstance(spec, dict) else None)
                if price is None and node.get("lowPrice") == node.get("highPrice"):
                    price = node.get("lowPrice")
                try:
                    price = float(str(price).replace(",", "")) if price is not None else None
                except ValueError:
                    price = None
                offers.append((price, str(node.get("availability", "")).rstrip("/").split("/")[-1]))
            for v in node.values():
                walk(v)

    for block in page.jsonld:
        try:
            walk(json.loads(block, strict=False))
        except ValueError:
            pass
    if not offers and page.meta.get("product:price:amount"):
        try:
            offers.append((float(page.meta["product:price:amount"].replace(",", "")), ""))
        except ValueError:
            pass
    return offers


SCHEMA_AVAILABILITY = {"InStock": "in_stock", "OutOfStock": "out_of_stock", "SoldOut": "out_of_stock",
                       "PreOrder": "preorder", "BackOrder": "backorder"}


def check_pages(rows, limit, delay):
    errors, warnings, done = [], [], 0
    for n, r in enumerate(rows, 1):
        link, pid = r.get("link", ""), r.get("id") or f"row {n}"
        if not link.startswith(("http://", "https://")):
            continue
        if done >= limit:
            warnings.append(f"stopped at --max-pages {limit}; later products not compared")
            break
        done += 1
        status, _, _, html = fetch(link)
        if status != 200:
            errors.append(f"{pid}: product page returns {status or 'no response'}: {link}")
            continue
        offers = page_offers(html)
        prices = [p for p, _ in offers if p is not None]
        feed = money(r.get("sale_price") or r.get("price", ""))
        if not prices:
            warnings.append(f"{pid}: no price found in the page markup; check by hand: {link}")
        elif feed and not any(abs(feed[0] - p) < 0.005 for p in prices):
            shown = ", ".join(f"{p:.2f}" for p in sorted(set(prices)))
            errors.append(f"{pid}: price mismatch: feed {feed[0]:.2f}, page {shown}")
        states = {SCHEMA_AVAILABILITY[a] for _, a in offers if a in SCHEMA_AVAILABILITY}
        if states and r.get("availability") in AVAILABILITY and r["availability"] not in states:
            errors.append(f"{pid}: availability mismatch: feed {r['availability']}, page {', '.join(sorted(states))}")
        if delay:
            time.sleep(delay)
    return errors, warnings, done


def main():
    ap = argparse.ArgumentParser(description="Check a product feed.", usage=__doc__)
    ap.add_argument("feed")
    ap.add_argument("--check-pages", action="store_true")
    ap.add_argument("--max-pages", type=int, default=50)
    ap.add_argument("--delay", type=float, default=0.5)
    ap.add_argument("--currency", default="AUD")
    args = ap.parse_args()
    try:
        rows = read_feed(args.feed)
    except (OSError, ValueError, ET.ParseError, csv.Error) as e:
        print(f"Cannot read feed: {e}")
        return 2
    errors, warnings = check_feed(rows, args.currency.upper())
    compared = 0
    if args.check_pages:
        e, w, compared = check_pages(rows, args.max_pages, args.delay)
        errors += e
        warnings += w
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    print(f"{len(rows)} product(s), {compared} page(s) compared: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
