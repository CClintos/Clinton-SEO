#!/usr/bin/env python3
"""Check conversion pathways on pages: tap-to-call, forms, mobile viewport, CTA wording.
Usage: conversion_check.py URL_OR_FILE...
Static check only. It cannot prove a form delivers email. Always do a real test submission (owner approved) and confirm receipt."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse
CTA = re.compile(r"\b(call|book|get a quote|request|enquire|enquiry|contact|free (quote|consult|assessment)|schedule|talk to|get started|reserve)\b", re.I)
NEXT = re.compile(r"(what happens next|we.ll (call|reply|respond|get back)|within \d+|same day|next business day)", re.I)
if len(sys.argv) < 2:
    print(__doc__); sys.exit(1)
for t in sys.argv[1:]:
    if t.startswith("http"):
        st, fin, hdr, body = fetch(t)
    else:
        st, body = 200, open(t, encoding="utf-8", errors="ignore").read()
    p = parse(body); issues = []; txt = " ".join(" ".join(p.text).split())
    tel = [l["href"] for l in p.links if l["href"].startswith("tel:")]
    if not tel: issues.append("no tap-to-call link (tel:)")
    if "viewport" not in p.meta: issues.append("no viewport meta (mobile layout risk)")
    if not p.forms and not any(l["href"].startswith("mailto:") for l in p.links): issues.append("no form or email link")
    for i, f in enumerate(p.forms, 1):
        if not f["submit"]: issues.append(f"form {i}: no submit button found")
        if f["fields"] > 6: issues.append(f"form {i}: {f['fields']} fields (long forms lower mobile conversion; ask only what is needed to respond)")
        if not f["action"]: issues.append(f"form {i}: no action attribute (JS handler? verify delivery)")
    if not CTA.search(txt[:1500]): issues.append("no call-to-action wording near the top of the page")
    if not NEXT.search(txt): issues.append("does not say what happens after an enquiry")
    print(f"{t}  status {st}  forms {len(p.forms)}  tel links {len(tel)}")
    for i in issues: print("   -", i)
    if not issues: print("   no static issues found. Still test the form end to end.")
