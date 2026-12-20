#!/usr/bin/env python3
"""Summarise leads, qualification and revenue by channel and landing page.
Usage: lead_report.py templates/lead-register.csv [--month 2026-12] [--visits 1500] [--impressions 25000]
       lead_report.py REGISTER.csv --redact OUT.csv
--redact writes a copy that is safe to share with an AI model or a third-party tool: name, email, phone and
address columns are replaced by a short one-way hash (same person, same code), free-text columns (notes,
message, comments) are dropped, and emails and phone numbers are masked in every other cell. Check the
output before sharing: redaction cannot catch everything.
Register columns: date,channel,landing_page,type,qualified,won,value,notes   (qualified/won: yes/no/blank)
Keep personal details OUT of the register; use a lead ID or initials."""
import sys, os, re, csv, hashlib, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, num
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--month", default=""); ap.add_argument("--visits", type=float, default=0); ap.add_argument("--impressions", type=float, default=0); ap.add_argument("--redact", metavar="OUT.csv"); a = ap.parse_args()

PII_COL = re.compile(r"(^|_)(name|first|last|surname|email|e-mail|phone|mobile|tel|contact|address|street)($|_)", re.I)
FREE_COL = re.compile(r"^(notes?|message|comments?|enquiry_text|details|description)$", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
PHONE = re.compile(r"(?<!\d)(\+?\d[\d ()-]{7,}\d)(?!\d)")


def redact(src, out):
    rows = read_csv(src)
    if not rows:
        sys.exit("nothing to redact")
    cols = [c for c in rows[0].keys() if c and not FREE_COL.match(c.strip())]
    dropped = [c for c in rows[0].keys() if c and FREE_COL.match(c.strip())]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader()
        for r in rows:
            clean = {}
            for c in cols:
                v = (r.get(c) or "").strip()
                if v and PII_COL.search(c.strip()):
                    v = "id-" + hashlib.sha256(v.lower().encode("utf-8")).hexdigest()[:8]
                else:
                    v = PHONE.sub("[phone]", EMAIL.sub("[email]", v))
                clean[c] = v
            w.writerow(clean)
    print(f"redacted {len(rows)} rows -> {out}; hashed: {', '.join(c for c in cols if PII_COL.search(c)) or 'none'}; dropped free text: {', '.join(dropped) or 'none'}")
    print("Check the file before sharing it: redaction cannot catch every personal detail.")
    sys.exit(0)


if a.redact:
    redact(a.csv, a.redact)
yes = lambda v: str(v or "").strip().lower() in ("y", "yes", "true", "1")
rows = [r for r in read_csv(a.csv) if (not a.month or (r.get("date") or "").startswith(a.month))]
def summ(items):
    n = len(items); q = sum(yes(r.get("qualified")) for r in items); w = sum(yes(r.get("won")) for r in items)
    v = sum(num(r.get("value")) for r in items if yes(r.get("won")))
    return n, q, w, v
n, q, w, v = summ(rows)
print(f"Period: {a.month or 'all'}\nFUNNEL")
if a.impressions: print(f"  Organic impressions : {a.impressions:,.0f}")
if a.visits: print(f"  Website visits      : {a.visits:,.0f}")
print(f"  Enquiries           : {n}\n  Qualified leads     : {q}  ({q/n*100 if n else 0:.0f}% of enquiries)\n  New customers       : {w}  ({w/q*100 if q else 0:.0f}% of qualified)\n  Revenue won         : ${v:,.0f}")
if a.visits and n: print(f"  Visit to enquiry    : {n/a.visits*100:.1f}%")
for field, label in (("channel", "BY CHANNEL"), ("landing_page", "BY LANDING PAGE"), ("type", "BY ENQUIRY TYPE")):
    g = collections.defaultdict(list)
    for r in rows: g[(r.get(field) or "").strip() or "unknown"].append(r)
    print("\n" + label)
    for k, items in sorted(g.items(), key=lambda kv: -len(kv[1]))[:12]:
        a1, b1, c1, d1 = summ(items); print(f"  {k[:45]:45} enq {a1:3}  qual {b1:3}  won {c1:3}  ${d1:,.0f}")
unk = sum(1 for r in rows if (r.get("channel") or "").strip().lower() in ("", "unknown"))
if unk: print(f"\nWARNING: {unk} lead(s) have no channel recorded. Ask 'how did you find us?' on every enquiry and fix tracking.")
print("\nMeasured = rows in the register. A phone tap is not a call and a form fill is not a qualified lead; keep those separate.")
