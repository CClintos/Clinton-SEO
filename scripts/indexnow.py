#!/usr/bin/env python3
"""Usage: indexnow.py HOST KEY URL [URL ...]
The key file must exist at https://HOST/KEY.txt containing KEY.
Testing: set INDEXNOW_ENDPOINT to post somewhere other than api.indexnow.org."""
import os, sys, json, urllib.request, urllib.error
host, key, urls = sys.argv[1], sys.argv[2], sys.argv[3:]
body = json.dumps({"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": urls}).encode()
r = urllib.request.Request(os.environ.get("INDEXNOW_ENDPOINT", "https://api.indexnow.org/indexnow"), body, {"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(r, timeout=20) as x: print("HTTP", x.status)
except urllib.error.HTTPError as e: print("HTTP", e.code, e.read()[:200])
