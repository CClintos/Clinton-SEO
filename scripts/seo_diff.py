#!/usr/bin/env python3
"""Before and after comparison of SEO-critical page elements (regression check).
Usage: seo_diff.py snap URL_OR_FILE... --out before.json
       seo_diff.py diff before.json after.json
Run snap before a change and again after; diff shows exactly what moved. Accepts URLs or local .html files."""
import sys, os, json, hashlib, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, read_text_any

def snap(target):
    if target.startswith("http"):
        st, fin, hdr, body = fetch(target)
    else:
        st, fin, hdr, body = 200, target, {}, read_text_any(target)
    p = parse(body)
    xr = {k.lower(): v for k, v in hdr.items()}.get("x-robots-tag", "").lower()
    return dict(status=st, final_url=fin, title=p.title, description=p.meta.get("description", ""), h1=p.h1, h2_count=len(p.h2),
                canonical=p.canonical, robots=p.meta.get("robots", ""), noindex_header="noindex" in xr,
                words=len(p.words()), jsonld_types=sorted(set(re.findall(r'"@type"\s*:\s*"([^"]+)"', " ".join(p.jsonld)))),
                links=len(p.links), tel_links=sum(1 for l in p.links if l["href"].startswith("tel:")),
                forms=len(p.forms), imgs_no_alt=sum(1 for i in p.imgs if not (i.get("alt") or "").strip()),
                body_hash=hashlib.md5(" ".join(p.words()).encode()).hexdigest()[:10])

if len(sys.argv) > 2 and sys.argv[1] == "snap":
    args = sys.argv[2:]; out = "snapshot.json"
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; args = args[:i] + args[i + 2:]
    json.dump({t: snap(t) for t in args}, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("saved", out, "for", len(args), "page(s)")
elif len(sys.argv) == 4 and sys.argv[1] == "diff":
    a, b = json.loads(read_text_any(sys.argv[2])), json.loads(read_text_any(sys.argv[3]))
    sev = {"status": "HIGH", "canonical": "HIGH", "robots": "HIGH", "noindex_header": "HIGH", "title": "MED", "h1": "MED", "jsonld_types": "MED", "description": "LOW"}
    changed = 0
    for u in sorted(set(a) | set(b)):
        if u not in a or u not in b:
            print("ONLY IN ONE SNAPSHOT:", u); continue
        for k in a[u]:
            if a[u][k] != b[u].get(k):
                changed += 1; print(f"[{sev.get(k, 'INFO')}] {u}\n   {k}: {a[u][k]!r} -> {b[u].get(k)!r}")
    print(f"{changed} difference(s). HIGH items are usually accidental: check them first.")
else:
    print(__doc__); sys.exit(1)
