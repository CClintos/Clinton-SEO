#!/usr/bin/env python3
"""Speed check: CrUX field data (what Google uses) plus PageSpeed Insights lab runs.
Usage: performance_check.py URL... [--strategy mobile] [--key API_KEY] [--history] [--runs 3] [--save perf.json]
       performance_check.py --crawl crawl.csv [--max 8]      (one URL per template from crawl_audit.py)
       performance_check.py --compare before.json after.json
Key: --key, CRUX_API_KEY or PSI_API_KEY. PageSpeed runs without one at a lower rate; the CrUX API needs one.
Field figures are the 75th percentile of real Chrome visits over 28 days (URL first, then the whole origin).
Lab figures are one simulated load, so the median of --runs is shown. Small sites often have no field data.
Testing: set PSI_ENDPOINT and CRUX_ENDPOINT (base ending /records) to call something other than Google."""
import sys, os, json, csv, time, argparse, statistics, urllib.parse, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import UA, read_text_any, read_csv

PSI = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
CRUX = "https://chromeuxreport.googleapis.com/v1/records"
# our key: (CrUX metric name, good up to, poor above)
CORE = {"field_lcp_ms": ("largest_contentful_paint", 2500, 4000),
        "field_inp_ms": ("interaction_to_next_paint", 200, 500),
        "field_cls": ("cumulative_layout_shift", 0.1, 0.25)}
EXTRA = {"field_ttfb_ms": "experimental_time_to_first_byte"}
SUBPARTS = {f"lcp_image_{s}_ms": f"largest_contentful_paint_image_{s}"
            for s in ("time_to_first_byte", "resource_load_delay", "resource_load_duration", "element_render_delay")}
NOISE = {"field_lcp_ms": 100, "field_inp_ms": 20, "field_cls": 0.02, "field_ttfb_ms": 100}
BACKOFF = 5.0


def request(url, body=None, timeout=90, tries=5):
    """(status, parsed JSON or {}). Waits and retries on 429, honouring Retry-After."""
    data = None if body is None else json.dumps(body).encode()
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                return e.code, {}
            after = e.headers.get("Retry-After", "")
            wait = min(float(after), 120) if after.isdigit() else BACKOFF * 2 ** attempt
            print(f"429 rate limit: waiting {wait:.0f}s", file=sys.stderr)
            time.sleep(wait)
        except Exception:
            return 0, {}
    return 0, {}


def rating(key, v):
    _, good, poor = CORE[key]
    return "good" if v <= good else "poor" if v > poor else "needs improvement"


def crux(endpoint, key, url, form, history):
    """(status, scope, record). Tries the URL, then its origin; status 404 means no data for either."""
    u = urllib.parse.urlsplit(url)
    method = ":queryHistoryRecord" if history else ":queryRecord"
    metrics = [m[0] for m in CORE.values()] + list(EXTRA.values()) + ([] if history else list(SUBPARTS.values()))
    st = 404
    for scope, ident in (("url", url), ("origin", f"{u.scheme}://{u.netloc}")):
        body = {scope: ident, "metrics": metrics}
        if form != "ALL":
            body["formFactor"] = form
        if history:
            body["collectionPeriodCount"] = 40
        st, j = request(endpoint + method + ("?" + urllib.parse.urlencode({"key": key}) if key else ""), body, timeout=30)
        if st == 200 and j.get("record", {}).get("metrics"):
            return st, scope, j["record"]
        if st not in (200, 404):
            return st, scope, {}
    return 404, "", {}


def value(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if f != f else int(f) if f == int(f) and not isinstance(v, str) else f


def trend(key, values):
    """improving, stable or degrading: median of the latest third of periods against the earliest third.
    A move must be over 10% and over a small absolute floor. Our rule of thumb, not a Google definition."""
    v = [x for x in values if x is not None]
    if len(v) < 8:
        return None
    n = len(v) // 3
    a, b = statistics.median(v[:n]), statistics.median(v[-n:])
    if abs(b - a) <= max(a * 0.1, NOISE.get(key, 0)):
        return "stable", a, b, len(v)
    return ("improving" if b < a else "degrading"), a, b, len(v)


def field_report(url, endpoint, key, form, history, out):
    st, scope, rec = crux(endpoint, key, url, form, False)
    if st == 404:
        print(f"{url} field: insufficient field data, lab only (CrUX has no record for this URL or its origin, {form})")
        return
    if st != 200:
        print(f"{url} field: CrUX API error {st}; no field figures")
        return
    source = f"CrUX {'this URL' if scope == 'url' else 'whole origin (no URL data)'}, {form}, p75"
    out["field_source"] = source
    end = rec.get("collectionPeriod", {}).get("lastDate")
    print(f"{url} field ({source}" + (f", to {end['year']}-{end['month']:02d}-{end['day']:02d}" if end else "") + "):")
    m = rec["metrics"]
    for ours, name in list({k: v[0] for k, v in CORE.items()}.items()) + list(EXTRA.items()) + list(SUBPARTS.items()):
        v = value(m.get(name, {}).get("percentiles", {}).get("p75"))
        if v is None:
            if ours in CORE:
                print(f"   {ours}: insufficient field data")
            continue
        out[ours] = v
        print(f"   {ours}: {v} (field)" + (f" {rating(ours, v)}" if ours in CORE else ""))
    if not history:
        return
    st, scope, rec = crux(endpoint, key, url, form, True)
    if st != 200:
        print("   history: no field history" if st == 404 else f"   history: CrUX API error {st}")
        return
    for ours, name in list({k: v[0] for k, v in CORE.items()}.items()) + list(EXTRA.items()):
        series = [value(x) for x in rec["metrics"].get(name, {}).get("percentilesTimeseries", {}).get("p75s", [])]
        t = trend(ours, series)
        if t:
            out.setdefault("trend", {})[ours] = t[0]
            print(f"   history ({'URL' if scope == 'url' else 'origin'}, field): {ours} {t[0]}, {t[1]:g} -> {t[2]:g} over {t[3]} weekly periods")
        elif series:
            print(f"   history: {ours} has too few periods with data to call a trend")


def lab_report(url, endpoint, key, strategy, runs, out):
    q = [("url", url), ("strategy", strategy), ("category", "performance"), ("category", "seo"), ("category", "accessibility")]
    if key:
        q.append(("key", key))
    results, field, error = [], {}, None
    for _ in range(runs):
        st, j = request(endpoint + "?" + urllib.parse.urlencode(q))
        if st != 200 or "lighthouseResult" not in j:
            error = st
            break
        lh = j["lighthouseResult"]
        au, cat = lh["audits"], lh["categories"]
        results.append(dict(performance=cat["performance"]["score"] * 100, seo=cat["seo"]["score"] * 100,
                            accessibility=cat["accessibility"]["score"] * 100, lcp_ms=au["largest-contentful-paint"]["numericValue"],
                            cls=au["cumulative-layout-shift"]["numericValue"], tbt_ms=au["total-blocking-time"]["numericValue"]))
        field = j.get("loadingExperience", {})
    if error is not None:
        print(url, "-> API error", error, "(quota? add --key)")
    if results:
        med = {k: statistics.median(r[k] for r in results) for k in results[0]}
        r = {k: round(v, 3) if k == "cls" else round(v) for k, v in med.items()}
        out.update(r)
        print(f"{url} lab (PageSpeed, median of {len(results)} run(s), {strategy}): {r}")
    return field


def psi_field(url, field, out):
    m = field.get("metrics", {})
    got = {}
    for ours, name in (("field_lcp_ms", "LARGEST_CONTENTFUL_PAINT_MS"), ("field_inp_ms", "INTERACTION_TO_NEXT_PAINT")):
        if name in m:
            got[ours] = m[name]["percentile"]
    if got:
        scope = "whole origin" if field.get("origin_fallback") else "this URL"
        out.update(got)
        out.setdefault("field_source", f"CrUX via PageSpeed, {scope}, p75")
        print(f"{url} field (CrUX via PageSpeed, {scope}, p75): {got}")
    elif "field_source" not in out:
        print(f"{url} field: insufficient field data, lab only")


def template_of(url):
    parts = [p for p in urllib.parse.urlsplit(url).path.split("/") if p]
    if not parts:
        return "home"
    if len(parts) > 1:
        return f"/{parts[0]}/*"
    named = next((n for n in ("contact", "about") if n in parts[0].lower()), None)
    return named or "top-level page"


def from_crawl(path, limit):
    picked = {}
    rows = sorted(read_csv(path), key=lambda r: (int(r.get("depth") or 0), r.get("url", "")))
    for r in rows:
        if r.get("status") not in ("200", None) or str(r.get("noindex", "")).lower() in ("yes", "true", "1") or r.get("redirect_hops") not in ("0", "", None):
            continue
        picked.setdefault(template_of(r["url"]), r["url"])
    order = sorted(picked.items(), key=lambda kv: (kv[0] != "home", kv[0]))[:limit]
    for t, u in order:
        print(f"template {t}: {u}")
    return [u for _, u in order]


def main():
    global BACKOFF
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("urls", nargs="*"); ap.add_argument("--strategy", default="mobile", choices=["mobile", "desktop"])
    ap.add_argument("--form-factor", choices=["PHONE", "DESKTOP", "TABLET", "ALL"]); ap.add_argument("--key", default="")
    ap.add_argument("--history", action="store_true"); ap.add_argument("--runs", type=int, default=3); ap.add_argument("--save")
    ap.add_argument("--crawl"); ap.add_argument("--max", type=int, default=8); ap.add_argument("--backoff", type=float, default=BACKOFF)
    ap.add_argument("--compare", nargs=2)
    a = ap.parse_args()
    BACKOFF = a.backoff
    if a.compare:
        b, c = (json.loads(read_text_any(x)) for x in a.compare)
        for u in c:
            if u in b:
                for k, v in c[u].items():
                    if isinstance(v, (int, float)) and b[u].get(k) is not None and v != b[u][k]:
                        print(f"{u}\n   {k}: {b[u][k]} -> {v} [{'field' if k.startswith(('field_', 'lcp_image')) else 'lab'}]")
        return 0
    urls = a.urls + (from_crawl(a.crawl, a.max) if a.crawl else [])
    if not urls:
        print(__doc__)
        return 1
    psi_key = a.key or os.environ.get("PSI_API_KEY", "")
    crux_key = a.key or os.environ.get("CRUX_API_KEY", "") or os.environ.get("PSI_API_KEY", "")
    crux_url = os.environ.get("CRUX_ENDPOINT")
    if not crux_url and crux_key and not os.environ.get("PSI_ENDPOINT"):
        crux_url = CRUX
    if not crux_url:
        print("CrUX API not called (it needs a key); field figures below come from the PageSpeed response only.")
    form = a.form_factor or ("PHONE" if a.strategy == "mobile" else "DESKTOP")
    res = {}
    for u in urls:
        out = {}
        field = lab_report(u, os.environ.get("PSI_ENDPOINT", PSI), psi_key, a.strategy, max(1, a.runs), out)
        if crux_url:
            field_report(u, crux_url, crux_key, form, a.history, out)
        else:
            psi_field(u, field or {}, out)
        if out:
            res[u] = out
    if a.save:
        with open(a.save, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
