#!/usr/bin/env python3
"""Usage: sitemap_check.py https://example.com/sitemap.xml
Fetches each URL, reports status, title, canonical. Politeness: 0.3s delay."""
import sys, re, time, urllib.request
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "sitemap-check"})
    with urllib.request.urlopen(r, timeout=20) as x: return x.status, x.read().decode("utf-8","replace")
st, xml = get(sys.argv[1]); urls = re.findall(r"<loc>\s*(.*?)\s*</loc>", xml)
print(len(urls), "urls")
for u in urls:
    try: s, h = get(u)
    except Exception as e: print("ERR", u, e); continue
    t = re.search(r"(?is)<title>(.*?)</title>", h); c = re.search(r'(?i)<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', h)
    flag = "" if (s == 200 and t and c) else "  <-- check"
    print(s, u, "|", (t.group(1).strip()[:60] if t else "NO TITLE"), "|", (c.group(1) if c else "NO CANONICAL"), flag); time.sleep(0.3)
