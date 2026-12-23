#!/usr/bin/env python3
"""Fill templates/client-monthly-report.md from exports: leads first, then traffic, then rankings.
Usage: monthly_report.py --business "Example Plumbing" --month 2026-12 --register leads.csv --out report.md
                         [--gsc-archive DIR --site NAME] [--gbp export.csv] [--ga4 ga4.csv]
                         [--notes notes.json] [--currency AUD] [--template FILE]
--gsc-archive is the folder gsc_snapshot.py writes (DIR/NAME/YYYY-MM/*.csv): it supplies last month and the
same month last year, including months Search Console no longer keeps (16 month limit).
--ga4 is a CSV with columns month,organic_sessions. --gbp is a Business Profile performance CSV.
--notes is JSON with any of: summary_why, work, working, maps_ai, next_steps, needed (text or list of lines).
Writes the report and, beside it, an SVG chart. A missing figure says "no data", never zero.
Register dates can be YYYY-MM-DD or day first (3/12/2026). Leads with a date it cannot read are listed in a warning and in the caveats.
Check the draft before it goes to the client. Exit 0 written, 2 unusable input."""
import os, sys, re, csv, json, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, read_text_any, num, pick, month_key
from lead_report import summ, is_spam, is_ai, money, cell, undated, undated_warning
from gbp_report import load_csv

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "client-monthly-report.md")
NONE = "no data"


def shift(month, by):
    y, m = map(int, month.split("-"))
    n = y * 12 + m - 1 + by
    return f"{n // 12}-{n % 12 + 1:02d}"


def gsc_month(folder, month):
    """Totals for one archived month, or None. Uses the kind that hides least: device, country, page, query."""
    if not folder:
        return None
    for kind in ("device", "country", "page", "query"):
        path = os.path.join(folder, month, kind + ".csv")
        if os.path.exists(path):
            rows = read_csv(path)
            imp = sum(num(r.get("impressions")) for r in rows)
            pos = sum(num(r.get("position")) * num(r.get("impressions")) for r in rows) / imp if imp else None
            return dict(clicks=sum(num(r.get("clicks")) for r in rows), impressions=imp, position=pos, kind=kind)
    return None


def change(now, then):
    if now is None or then is None:
        return ""
    if not then:
        return " (from zero)" if now else " (no change)"
    return f" ({(now - then) / then * 100:+.0f}%)"


def show(v, kind="count", currency="AUD"):
    if v is None:
        return NONE
    if kind == "money":
        return money(v, currency)
    if kind == "position":
        return f"{v:.1f}"
    return f"{v:,.0f}"


def chart(months, series):
    """Small SVG: one bar panel per series. A month with no data has no bar and says so."""
    width, panel = 60 * len(months) + 20, 150
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{panel * len(series)}" font-family="sans-serif" font-size="11">']
    for i, (title, values) in enumerate(series):
        top = i * panel
        peak = max([v for v in values if v is not None] or [0]) or 1
        out.append(f'<text x="10" y="{top + 18}" font-size="13">{title}</text>')
        for j, (m, v) in enumerate(zip(months, values)):
            x = 10 + j * 60
            h = 0 if v is None else round(v / peak * 90)
            out.append(f'<rect x="{x + 8}" y="{top + 125 - h}" width="40" height="{h}" fill="#2b6cb0"/>')
            out.append(f'<text x="{x + 28}" y="{top + 120 - h}" text-anchor="middle">{"n/a" if v is None else f"{v:,.0f}"}</text>')
            out.append(f'<text x="{x + 28}" y="{top + 140}" text-anchor="middle">{m}</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def bullets(value, default):
    if not value:
        return default
    if isinstance(value, list):
        return "\n".join(f"- {v}" for v in value)
    return str(value)


def main():
    ap = argparse.ArgumentParser(description="Monthly client report. See the file header.")
    ap.add_argument("--business", required=True); ap.add_argument("--month", required=True); ap.add_argument("--register", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--gsc-archive"); ap.add_argument("--site"); ap.add_argument("--gbp")
    ap.add_argument("--ga4"); ap.add_argument("--notes"); ap.add_argument("--currency", default="AUD"); ap.add_argument("--template", default=TEMPLATE)
    a = ap.parse_args()
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", a.month):
        print("error: --month must be YYYY-MM", file=sys.stderr); return 2
    if bool(a.gsc_archive) != bool(a.site):
        print("error: give --gsc-archive and --site together", file=sys.stderr); return 2
    try:
        template = read_text_any(a.template)
        register = read_csv(a.register)
        notes = json.loads(read_text_any(a.notes)) if a.notes else {}
        gbp = load_csv(a.gbp, a.month) if a.gbp else {}
        ga4 = {month_key(pick(r, "month")): num(pick(r, "organic_sessions")) for r in read_csv(a.ga4)} if a.ga4 else {}
    except (OSError, ValueError) as e:
        print("error:", e, file=sys.stderr); return 2
    folder = os.path.join(a.gsc_archive, a.site) if a.gsc_archive else None
    periods = [a.month, shift(a.month, -1), shift(a.month, -12)]
    first = min((m for m in (month_key(r.get("date")) for r in register) if m), default="")

    def leads(month):
        rows = [r for r in register if month_key(r.get("date")) == month and not is_spam(r)]
        if not rows and (not first or month < first):
            return None
        return rows

    table = {}
    for i, month in enumerate(periods):
        rows, gsc = leads(month), gsc_month(folder, month)
        n, q, w, v = summ(rows) if rows is not None else (None,) * 4
        g = gbp.get(month, {})
        table[i] = dict(enq=n, qual=q, won=w, rev=v, ai=None if rows is None else sum(is_ai(r) for r in rows),
                        imp=gsc and gsc["impressions"], clicks=gsc and gsc["clicks"], pos=gsc and gsc["position"],
                        sessions=ga4.get(month), calls=g.get("calls"), directions=g.get("directions"), web=g.get("website_clicks"))
    fields = {"business": a.business, "month": a.month, "prev_month": periods[1], "year_ago": periods[2]}
    for key in ("enq", "qual", "won", "rev", "ai", "imp", "clicks", "pos", "sessions", "calls", "directions", "web"):
        kind = "money" if key == "rev" else "position" if key == "pos" else "count"
        for i, suffix in enumerate(("now", "prev", "year")):
            fields[f"{key}_{suffix}"] = show(table[i][key], kind, a.currency)

    def compare(key, label, i):
        now, then = table[0][key], table[i][key]
        if now is None or then is None:
            return f"{label}: {show(now)} in {a.month}; no data for {periods[i]}."
        return f"{label}: {show(now)} in {a.month} against {show(then)} in {periods[i]}{change(now, then)}."

    fields["summary"] = " ".join([compare("enq", "Enquiries", 1), compare("enq", "Enquiries", 2)] + ([str(notes["summary_why"])] if notes.get("summary_why") else []))
    fields["yoy"] = "Year on year: " + compare("enq", "enquiries", 2) + " " + compare("clicks", "organic clicks", 2)
    now = leads(a.month) or []
    pages = {}
    for r in now:
        pages[cell(r, "landing_page") or "unknown"] = pages.get(cell(r, "landing_page") or "unknown", 0) + 1
    top = [f"- {p}: {n} enquir{'y' if n == 1 else 'ies'}" for p, n in sorted(pages.items(), key=lambda kv: -kv[1])[:5]]
    fields["working"] = bullets(notes.get("working"), "\n".join(top) or "No enquiries recorded this month.")
    fields["work"] = bullets(notes.get("work"), "Nothing recorded for this month.")
    fields["maps_ai"] = bullets(notes.get("maps_ai"), "No map position or AI prompt sample this month.")
    fields["next_steps"] = bullets(notes.get("next_steps"), "To be agreed.")
    fields["needed"] = bullets(notes.get("needed"), "Please update qualified and won for this month's enquiries.")
    used = ["lead register"] + (["Search Console archive"] if folder else []) + (["GA4 export"] if a.ga4 else []) + (["Business Profile export"] if a.gbp else [])
    fields["sources"] = ", ".join(used)
    spam = sum(1 for r in register if month_key(r.get("date")) == a.month and is_spam(r))
    unknown = sum(1 for r in now if cell(r, "channel") in ("", "unknown"))
    caveats = ["Website figures miss visitors who decline the consent banner or block analytics.",
               "Visits from AI apps often show as Direct, so the AI figure is likely low.",
               f"Spam left out of the enquiry count: {spam}.",
               "Business Profile calls are button clicks, not answered calls.",
               "Small numbers move a lot from month to month."]
    lost = undated(register)
    if lost:
        print(undated_warning(lost), file=sys.stderr)
        caveats.append(f"{len(lost)} enquir{'y has' if len(lost) == 1 else 'ies have'} no readable date and {'is' if len(lost) == 1 else 'are'} not counted.")
    if unknown:
        caveats.append(f"{unknown} enquiries have no recorded source.")
    fields["caveats"] = "\n".join(f"- {c}" for c in caveats)

    months = [shift(a.month, i) for i in range(-5, 1)]
    if periods[2] not in months:
        months = [periods[2]] + months
    series = []
    for title, getter in (("Enquiries", lambda m: None if leads(m) is None else len(leads(m))),
                          ("Clicks from Google search", lambda m: (gsc_month(folder, m) or {}).get("clicks"))):
        series.append((title, [getter(m) for m in months]))
    svg = os.path.splitext(a.out)[0] + ".svg"
    fields["chart"] = f"![Enquiries and search clicks]({os.path.basename(svg)})"

    missing = sorted(set(re.findall(r"\{\{(\w+)\}\}", template)) - set(fields))
    if missing:
        print("error: the template has placeholders this script cannot fill:", ", ".join(missing), file=sys.stderr); return 2
    report = re.sub(r"\{\{(\w+)\}\}", lambda m: fields[m.group(1)], template)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(report)
    with open(svg, "w", encoding="utf-8", newline="\n") as f:
        f.write(chart(months, series))
    print(f"Wrote {a.out} and {svg}. Read it through before it goes to the client.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
