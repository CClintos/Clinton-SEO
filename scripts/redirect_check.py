#!/usr/bin/env python3
"""Usage: redirect_check.py BASE_URL RULES.csv   (csv: old_path,new_path per line)
Checks the old path 301s to the new path and the new path returns 200. Run after adding rules."""
import sys, csv, urllib.request, urllib.error
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op = urllib.request.build_opener(NoRedirect)
base = sys.argv[1].rstrip("/")
for old,new in csv.reader(open(sys.argv[2], newline="", encoding="utf-8-sig")):
    try: r=op.open(base+old,timeout=20); s,l=r.status,""
    except urllib.error.HTTPError as e: s,l=e.code,e.headers.get("Location","")
    ok = s==301 and l.rstrip("/").endswith(new.rstrip("/"))
    try: t=urllib.request.urlopen(base+new,timeout=20).status
    except Exception as e: t=str(e)[:30]
    print("OK " if ok and t==200 else "BAD", old, s, l, "target", t)
