#!/usr/bin/env python3
"""Send qualify_lead and close_convert_lead to GA4 from the lead register (Measurement Protocol).
Usage: lead_to_ga4.py register.csv --measurement-id G-XXXXXXX [--currency AUD]               (dry run)
       lead_to_ga4.py register.csv --measurement-id G-XXXXXXX --send --log sent.csv [--eu]
       add --validate to post to Google's debug endpoint, which records nothing.
The register needs two columns beside the usual ones: lead_id (your own reference, not a name) and
ga4_client_id (the client_id the website stored with the enquiry). Optional: ga4_session_id.
status qualified sends qualify_lead; status won (or won = yes) sends close_convert_lead.
Only client_id, session_id, the event name, value and currency are sent. No names, phones, emails or notes.
The API secret comes from the GA4_API_SECRET environment variable and is never printed.
GA4 answers 204 even for a bad payload, so run --validate first. --log stops the same event going twice.
Events are dated when sent (GA4 only backdates 72 hours). Sends need the owner's approval.
If CLINTON_SEO_LEDGER is set, calls are recorded there. Testing: GA4_MP_ENDPOINT replaces the host.
Exit 0 ok, 1 a send failed, 2 unusable input."""
import os, sys, re, csv, json, argparse, datetime, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, num, ledger_append
from lead_report import is_spam, won, cell

CLIENT_ID = re.compile(r"^(?:GA\d\.\d\.)?(\d{5,12}\.\d{9,11})$")


def events(rows, currency):
    """Return (list of (lead_id, payload), list of skip reasons)."""
    out, skipped = [], []
    for i, r in enumerate(rows, 2):
        name = None
        if not is_spam(r):
            name = "close_convert_lead" if won(r) else "qualify_lead" if cell(r, "status") == "qualified" else None
        if not name:
            continue
        lead = (r.get("lead_id") or "").strip()
        m = CLIENT_ID.match((r.get("ga4_client_id") or "").strip())
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", lead):
            skipped.append(f"row {i}: lead_id must be a short reference (letters, digits, - or _)"); continue
        if not m:
            skipped.append(f"row {i} ({lead}): no usable ga4_client_id"); continue
        params = {}
        value = num(r.get("value")) if name == "close_convert_lead" else num(r.get("quote_value_aud")) if currency == "AUD" else 0
        if value:
            params.update(value=value, currency=currency)
        session = (r.get("ga4_session_id") or "").strip()
        if session.isdigit():
            params.update(session_id=session, engagement_time_msec=1)
        out.append((lead, {"client_id": m.group(1), "events": [{"name": name, "params": params}]}))
    return out, skipped


def main():
    ap = argparse.ArgumentParser(description="Lead statuses to GA4. See the file header.")
    ap.add_argument("csv"); ap.add_argument("--measurement-id", default=os.environ.get("GA4_MEASUREMENT_ID", ""))
    ap.add_argument("--currency", default="AUD"); ap.add_argument("--client", default="unnamed"); ap.add_argument("--eu", action="store_true")
    g = ap.add_mutually_exclusive_group(); g.add_argument("--send", action="store_true"); g.add_argument("--validate", action="store_true"); g.add_argument("--dry-run", action="store_true")
    ap.add_argument("--log")
    a = ap.parse_args()
    try:
        todo, skipped = events(read_csv(a.csv), a.currency.upper())
        done = {(r["lead_id"], r["event"]) for r in read_csv(a.log)} if a.log and os.path.exists(a.log) else set()
    except (OSError, KeyError) as e:
        print("error:", e, file=sys.stderr); return 2
    for s in skipped:
        print("skipped", s)
    todo = [(l, p) for l, p in todo if (l, p["events"][0]["name"]) not in done]
    if not (a.send or a.validate):
        print(f"DRY RUN: {len(todo)} event(s), nothing sent. Add --validate or --send.")
        for lead, payload in todo:
            print(f"  {lead}: {json.dumps(payload)}")
        return 0
    secret = os.environ.get("GA4_API_SECRET", "")
    if not (secret and a.measurement_id):
        print("error: set GA4_API_SECRET and give --measurement-id", file=sys.stderr); return 2
    if a.send and not a.log:
        print("error: --send needs --log, so that no event is sent twice", file=sys.stderr); return 2
    host = os.environ.get("GA4_MP_ENDPOINT") or ("https://region1.google-analytics.com" if a.eu else "https://www.google-analytics.com")
    url = host.rstrip("/") + ("/debug" if a.validate else "") + "/mp/collect?" + urllib.parse.urlencode({"measurement_id": a.measurement_id, "api_secret": secret})
    failed = 0
    for lead, payload in todo:
        name = payload["events"][0]["name"]
        req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                status, body = r.status, r.read(20000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            status, body = e.code, ""
        except Exception:
            status, body = 0, ""
        if os.environ.get("CLINTON_SEO_LEDGER"):
            ledger_append("ga4_mp", a.client)
        ok = 200 <= status < 300
        if ok and a.validate:
            try:
                messages = json.loads(body).get("validationMessages") or []
            except ValueError:
                messages, ok = [], False
            ok = ok and not messages
            for m in messages:
                print(f"  {lead}: {m.get('validationCode', '')} {m.get('description', '')}")
        print(f"{lead} {name}: HTTP {status or 'no response'}" + ("" if ok else " FAILED"))
        failed += not ok
        if ok and a.send:
            new = not os.path.exists(a.log)
            with open(a.log, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["lead_id", "event", "sent"])
                w.writerow([lead, name, datetime.date.today().isoformat()])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
