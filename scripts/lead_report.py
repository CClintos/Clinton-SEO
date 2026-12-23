#!/usr/bin/env python3
"""Summarise leads, qualification and revenue by channel and landing page.
Usage: lead_report.py templates/lead-register.csv [--month 2026-12] [--visits 1500] [--impressions 25000]
                      [--currency AUD] [--ga4-leads 40] [--gbp-calls 25]
       lead_report.py REGISTER.csv --redact OUT.csv
--ga4-leads (GA4 generate_lead count) and --gbp-calls (Business Profile call-button clicks) reconcile the
register against the other sources for the same period. Rows marked as spam (status or lost_reason "spam",
or a spam column set to yes) are counted separately and left out of every total.
--redact writes a copy that is safe to share with an AI model or a third-party tool: name, email, phone and
address columns are replaced by a short one-way hash (same person, same code), free-text columns (notes,
message, comments) are dropped, and emails and phone numbers are masked in every other cell. Check the
output before sharing: redaction cannot catch everything.
Register columns: date,channel,landing_page,type,status,qualified,won,value,how_heard,notes (qualified/won: yes/no/blank)
Dates: YYYY-MM-DD, or day first as Excel in Australia saves them (3/12/2026). With --month, rows whose date cannot be read are counted in a warning.
Keep personal details OUT of the register; use a lead ID or initials."""
import sys, os, re, csv, hashlib, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, num, month_key

PII_COL = re.compile(r"(^|_)(name|first|last|surname|email|e-mail|phone|mobile|tel|contact|address|street)($|_)", re.I)
FREE_COL = re.compile(r"^(notes?|message|comments?|enquiry_text|details|description)$", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
PHONE = re.compile(r"(?<!\d)(\+?\d[\d ()-]{7,}\d)(?!\d)")
# dates look like phone numbers to PHONE, so match them first and keep them: 2026-11-03, 03-11-2026
DATE_OR_PHONE = re.compile(r"(?<![\d-])(?P<date>20\d\d-[01]?\d-[0-3]?\d|[0-3]?\d-[01]?\d-20\d\d)(?![\d-])|" + PHONE.pattern)
AI = re.compile(r"\b(ai|chat ?gpt|copilot|perplexity|gemini|claude)\b", re.I)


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
                    v = DATE_OR_PHONE.sub(lambda m: m.group() if m.group("date") else "[phone]", EMAIL.sub("[email]", v))
                clean[c] = v
            w.writerow(clean)
    print(f"redacted {len(rows)} rows -> {out}; hashed: {', '.join(c for c in cols if PII_COL.search(c)) or 'none'}; dropped free text: {', '.join(dropped) or 'none'}")
    print("Check the file before sharing it: redaction cannot catch every personal detail.")


def cell(r, name):
    return str(r.get(name) or "").strip().lower()


def yes(v):
    return str(v or "").strip().lower() in ("y", "yes", "true", "1")


def is_spam(r):
    return cell(r, "status") == "spam" or yes(r.get("spam")) or (cell(r, "status") == "disqualified" and "spam" in cell(r, "lost_reason"))


def undated(rows):
    """Row numbers (as Excel shows them) of leads whose date cannot be read. Empty rows and spam are not leads."""
    return [i for i, r in enumerate(rows, 2) if any(str(v or "").strip() for v in r.values()) and not month_key(r.get("date")) and not is_spam(r)]


def undated_warning(lines):
    shown = ", ".join(map(str, lines[:10])) + (", ..." if len(lines) > 10 else "")
    return f"WARNING: {len(lines)} lead(s) have no date this script can read (rows {shown}), so they are not in any month. Use YYYY-MM-DD or day first, then run this again."


def is_ai(r):
    return bool(AI.search(cell(r, "channel").replace("_", " ")) or AI.search(cell(r, "how_heard")))


def qualified(r):
    return yes(r.get("qualified")) or cell(r, "status") in ("qualified", "won")


def won(r):
    return yes(r.get("won")) or cell(r, "status") == "won"


def summ(items):
    n = len(items); q = sum(qualified(r) for r in items); w = sum(won(r) for r in items)
    v = sum(num(r.get("value")) for r in items if won(r))
    return n, q, w, v


def money(v, currency="AUD"):
    return f"${v:,.0f}" if currency.upper() == "AUD" else f"{currency.upper()} {v:,.0f}"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--month", default=""); ap.add_argument("--visits", type=float, default=0); ap.add_argument("--impressions", type=float, default=0); ap.add_argument("--redact", metavar="OUT.csv")
    ap.add_argument("--currency", default="AUD"); ap.add_argument("--ga4-leads", type=int); ap.add_argument("--gbp-calls", type=int)
    a = ap.parse_args()
    if a.redact:
        redact(a.csv, a.redact)
        return 0
    register = read_csv(a.csv)
    everything = [r for r in register if not a.month or month_key(r.get("date")) == a.month]
    lost = undated(register) if a.month else []
    if lost: print(undated_warning(lost))
    rows = [r for r in everything if not is_spam(r)]
    spam = len(everything) - len(rows)
    n, q, w, v = summ(rows)
    print(f"Period: {a.month or 'all'}\nFUNNEL")
    if a.impressions: print(f"  Organic impressions : {a.impressions:,.0f}")
    if a.visits: print(f"  Website visits      : {a.visits:,.0f}")
    print(f"  Enquiries           : {n}\n  Qualified leads     : {q}  ({q/n*100 if n else 0:.0f}% of enquiries)\n  New customers       : {w}  ({w/q*100 if q else 0:.0f}% of qualified)\n  Revenue won         : {money(v, a.currency)}")
    if a.visits and n: print(f"  Visit to enquiry    : {n/a.visits*100:.1f}%")
    if spam: print(f"  Spam excluded       : {spam}")
    for field, label in (("channel", "BY CHANNEL"), ("landing_page", "BY LANDING PAGE"), ("type", "BY ENQUIRY TYPE")):
        g = collections.defaultdict(list)
        for r in rows: g[(r.get(field) or "").strip() or "unknown"].append(r)
        print("\n" + label)
        for k, items in sorted(g.items(), key=lambda kv: -len(kv[1]))[:12]:
            a1, b1, c1, d1 = summ(items); print(f"  {k[:45]:45} enq {a1:3}  qual {b1:3}  won {c1:3}  {money(d1, a.currency)}")
    ai = [r for r in rows if is_ai(r)]
    if ai:
        a1, b1, c1, d1 = summ(ai)
        tracked = sum(1 for r in ai if AI.search(cell(r, "channel").replace("_", " ")))
        print(f"\nAI ASSISTANT SEGMENT\n  enq {a1}  qual {b1}  won {c1}  {money(d1, a.currency)}  (channel says AI: {tracked}; only the caller or form said AI: {a1 - tracked})")
    if a.ga4_leads is not None or a.gbp_calls is not None:
        heard = sum(1 for r in rows if cell(r, "how_heard"))
        print("\nRECONCILIATION")
        print(f"  Register enquiries (spam excluded) : {n}")
        if a.ga4_leads is not None:
            print(f"  GA4 generate_lead events           : {a.ga4_leads}  (register minus GA4: {n - a.ga4_leads:+d})")
        print(f"  Rows with 'how did you hear'       : {heard} of {n}")
        if a.gbp_calls is not None:
            calls = sum(1 for r in rows if cell(r, "type") in ("call", "phone"))
            print(f"  Business Profile call clicks       : {a.gbp_calls}  (calls in register: {calls}; a click is not an answered call)")
        print("  Gaps are normal: consent banners, ad blockers and spam move these apart. Never add the sources together.")
    unk = sum(1 for r in rows if cell(r, "channel") in ("", "unknown"))
    if unk: print(f"\nWARNING: {unk} lead(s) have no channel recorded. Ask 'how did you find us?' on every enquiry and fix tracking.")
    print("\nMeasured = rows in the register. A phone tap is not a call and a form fill is not a qualified lead; keep those separate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
