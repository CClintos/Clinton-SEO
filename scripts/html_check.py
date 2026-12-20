#!/usr/bin/env python3
"""Structure check for HTML files. Usage: html_check.py FILE_OR_DIR ...
Flags unbalanced tags (div, section, nav, main, header, footer, ul, ol, table, a, p),
h1 count != 1, missing title/canonical, nav or footer missing, JSON-LD that does not parse,
links to retired Google Business Profile websites (*.business.site) and "message us on Google" CTAs
(Business Profile chat ended 31 Jul 2024)."""
import sys, re, json, pathlib
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import read_text_any  # noqa: E402
from html.parser import HTMLParser
PAIRED = {"div","section","nav","main","header","footer","ul","ol","table","a","p","article","aside","form","button","li"}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.err=[]
    def handle_starttag(s,t,a):
        if t in PAIRED: s.st.append((t,s.getpos()[0]))
    def handle_endtag(s,t):
        if t not in PAIRED: return
        if t=="li" or t=="p":
            # optional close tags: pop to matching if present
            for i in range(len(s.st)-1,-1,-1):
                if s.st[i][0]==t: del s.st[i:]; return
            return
        while s.st and s.st[-1][0] in ("li","p") and s.st[-1][0]!=t: s.st.pop()
        if s.st and s.st[-1][0]==t: s.st.pop()
        else: s.err.append(f"stray </{t}> line {s.getpos()[0]}")
def check(p):
    raw=read_text_any(p); out=[]; q=P(); q.feed(raw)
    out+=q.err; out+=[f"unclosed <{t}> line {l}" for t,l in q.st if t not in ("li","p")]
    if len(re.findall(r"(?i)<h1[\s>]",raw))!=1: out.append("h1 count != 1")
    if not re.search(r"(?i)<title>.+</title>",raw): out.append("no title")
    if not re.search(r'(?i)rel=["\']canonical',raw): out.append("no canonical")
    if not re.search(r"(?i)<nav[\s>]",raw): out.append("no nav")
    if not re.search(r"(?i)<footer[\s>]",raw): out.append("no footer")
    for m in sorted(set(re.findall(r'(?i)https?://[a-z0-9-]+\.business\.site\b[^\s"\'<>]*',raw))):
        out.append("retired Business Profile website link: "+m[:80])
    if re.search(r"(?i)(message|chat with) us (on|via) google|google business (chat|messag)",re.sub(r"(?s)<[^>]+>"," ",raw)):
        out.append("'message us on Google' CTA: Business Profile chat ended 31 Jul 2024")
    for m in re.finditer(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>',raw):
        try: json.loads(m.group(1))
        except Exception as e: out.append("bad JSON-LD: "+str(e)[:40])
    return out
a=[x for x in sys.argv[1:]]; files=[]
for x in a:
    x=pathlib.Path(x); files+= list(x.rglob("*.html")) if x.is_dir() else [x]
bad=0
for f in files:
    r=check(f)
    if r: bad+=1; print(f,"->","; ".join(r))
print(len(files),"files,",bad,"with issues"); sys.exit(1 if bad else 0)
