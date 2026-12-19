#!/usr/bin/env python3
"""Validate JSON-LD in files or URLs: parses, required properties, visible-content match, risky markup.
Usage: schema_validate.py FILE_OR_URL_OR_DIR...
Not a replacement for Google's Rich Results Test; catches the common mistakes offline."""
import sys, os, json, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse
REQ = {"LocalBusiness": ["name", "address", "telephone"], "Organization": ["name", "url"], "Service": ["name", "provider"],
       "Article": ["headline", "author", "datePublished"], "BlogPosting": ["headline", "author", "datePublished"],
       "FAQPage": ["mainEntity"], "BreadcrumbList": ["itemListElement"], "Product": ["name"], "Person": ["name"]}
SUB = {"Plumber", "Electrician", "Accountant", "AccountingService", "LegalService", "Attorney", "Dentist", "Physician", "MedicalClinic",
       "Restaurant", "RealEstateAgent", "HomeAndConstructionBusiness", "GeneralContractor", "RoofingContractor", "HVACBusiness",
       "ProfessionalService", "FinancialService", "AutomotiveBusiness", "Store"}
def nodes(o):
    if isinstance(o, list):
        for x in o: yield from nodes(x)
    elif isinstance(o, dict):
        if "@graph" in o: yield from nodes(o["@graph"])
        else: yield o
def check(label, html):
    p = parse(html); vis = " ".join(" ".join(p.text).split()).lower(); out = []
    if not p.jsonld: return [f"{label}: no JSON-LD found"]
    for raw in p.jsonld:
        try: data = json.loads(raw)
        except Exception as e:
            out.append(f"{label}: JSON does not parse ({str(e)[:50]})"); continue
        for n in nodes(data):
            ts = n.get("@type", []); ts = [ts] if isinstance(ts, str) else ts
            for t in ts:
                key = "LocalBusiness" if t in SUB else t
                for r in REQ.get(key, []):
                    if r not in n: out.append(f"{label}: {t} missing '{r}'")
                if key == "LocalBusiness" and "@id" not in n: out.append(f"{label}: {t} has no stable @id")
                if t in ("Review", "AggregateRating") or "aggregateRating" in n or "review" in n:
                    out.append(f"{label}: review/rating markup present. Only for real, visible reviews; a business rating its own LocalBusiness is not eligible for stars. Remove unless clearly compliant.")
                if t == "FAQPage":
                    out.append(f"{label}: FAQPage is valid but Google shows FAQ rich results mainly for authoritative government and health sites. Low value for most commercial pages; keep only if the FAQ is visible and useful.")
                    me = n.get("mainEntity") or []
                    for q in (me if isinstance(me, list) else [me]):
                        qt = (q.get("name") or "").lower().strip()
                        if qt and qt[:40] not in vis: out.append(f"{label}: FAQ question not visible on page: {qt[:60]}")
                if t in ("Article", "BlogPosting") and "dateModified" not in n: out.append(f"{label}: no dateModified (add only if true)")
    return out or [f"{label}: OK"]
if len(sys.argv) < 2:
    print(__doc__); sys.exit(1)
for a in sys.argv[1:]:
    paths = list(pathlib.Path(a).rglob("*.html")) if os.path.isdir(a) else [a]
    for x in paths:
        if str(x).startswith("http"): _, _, _, h = fetch(str(x))
        else: h = pathlib.Path(x).read_text(errors="ignore")
        for line in check(str(x), h): print(line)
