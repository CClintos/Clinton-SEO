#!/usr/bin/env python3
"""Offline tests for every script. Run: python -I tests/test_scripts.py  (Windows)  or  python3 -I tests/test_scripts.py
Optional filter: python -I tests/test_scripts.py crawl   (runs tests whose name contains "crawl").
Known defects are marked xfail with the work package that owns the fix (see docs/archive/roadmap-2026.md).
No test touches the internet: everything runs against tests/fixtures on 127.0.0.1."""
import csv, importlib, json, os, pathlib, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import FixtureServer, bash_path, FIXTURES, ROOT, SCRIPTS, have, main, run_script, skip, tempdir, test

sys.path.insert(0, str(SCRIPTS))
import _common  # noqa: E402

PAGES = FIXTURES / "pages"
DATA = FIXTURES / "data"
GSC = FIXTURES / "gsc"


# ---------------- _common ----------------
@test
def common_helpers():
    assert _common.num("1,234") == 1234 and _common.num("8%") == 8 and _common.num("$1,200") == 1200 and _common.num("x", 7) == 7
    assert _common.pick({"Top Queries": "a"}, "top queries") == "a"
    assert _common.norm_host("https://www.Example.com.au/x") == "example.com.au"
    p = _common.parse('<title>T</title><meta name="description" content="D"><h1>H</h1><a href="tel:1">c</a>'
                      '<form><input name=a><input type=hidden><button>Go</button></form><script type="application/ld+json">{"a":1}</script>')
    assert p.title == "T" and p.meta["description"] == "D" and p.h1 == ["H"] and p.forms[0]["fields"] == 1 and p.forms[0]["submit"]
    assert p.jsonld == ['{"a":1}'] and p.links[0]["href"] == "tel:1"


@test
def common_read_text_any():
    d = tempdir()
    (d / "bom.txt").write_bytes("\ufeffcaf\u00e9 \u2014 ok".encode("utf-8"))
    assert _common.read_text_any(d / "bom.txt") == "caf\u00e9 \u2014 ok"
    (d / "cp1252.txt").write_bytes(b"dash \x97 here")   # a Windows-1252 em dash is invalid UTF-8
    text = _common.read_text_any(d / "cp1252.txt")
    assert "\ufffd" in text and text.startswith("dash ") and text.endswith(" here"), "bad bytes must be visible, not dropped"
    assert _common.decode_bytes("caf\u00e9".encode("latin-1"), "iso-8859-1") == "caf\u00e9"
    assert _common.decode_bytes(b"x", "no-such-charset") == "x"


@test
def common_fetch_never_raises():
    with FixtureServer("site-static") as s:
        assert _common.fetch(s.url("/"))[0] == 200
        assert _common.fetch(s.url("/nope"))[0] == 404
    assert _common.fetch("http://127.0.0.1:9/unreachable", timeout=2)[0] == 0


# ---------------- crawl and links ----------------
@test
def crawl_audit_static_site():
    out_dir = tempdir() / "crawl"
    with FixtureServer("site-static") as s:
        run_script("crawl_audit.py", s.base, "--out", out_dir, expect=["Crawled", "Duplicate titles: 1", "H1 count not 1: 0"])
    rows = (out_dir / "crawl.csv").read_text(encoding="utf-8")
    assert "lonely.html" in rows, "sitemap seeding should find the orphan"
    assert (out_dir / "links.csv").exists()


def make_site(files, routes=None):
    """A throwaway fixture site on disk: files {relative path: text}, routes as in _routes.json. Returns the folder."""
    root = tempdir() / "site"
    for rel, text in files.items():
        f = root / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8")
    if routes: (root / "_routes.json").write_text(json.dumps(routes), encoding="utf-8")
    return root


def mini_page(title, body="", links=""):
    return f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>{title}</title><meta name="description" content="About {title}."></head><body><main><h1>{title}</h1><p>{body}</p>{links}</main></body></html>'


def crawl(site, *args, rc=0, expect=(), expect_not=()):
    out_dir = tempdir() / "crawl"
    with FixtureServer(site) as s:
        out = run_script("crawl_audit.py", s.base, "--out", out_dir, "--delay", "0", *args, rc=rc, expect=expect, expect_not=expect_not)
    return out, out_dir


@test
def crawl_audit_sitemap_index():
    out, d = crawl("site-wp-like", expect=["Sitemaps: 3 file(s) read (1 index), 6 URL(s) listed"])
    rows = (d / "crawl.csv").read_text(encoding="utf-8")
    assert "/orphan/" in rows and "/blog/hello/" in rows, "both child sitemaps should seed the crawl"
    assert "in_sitemap" in rows.splitlines()[0]


@test
def crawl_audit_wp_cases():
    out, d = crawl("site-wp-like")
    assert "chains of 2+ hops: 2; loops: 1" in out and "301 " in out and "302 " in out and "308 " in out, out
    assert "soft 404 (status 200 but the page says not found): 1" in out and "/missing-page/" in out
    assert "staging or test hosts linked or canonicalised to: 1" in out and "staging.example.test" in out
    assert "In the sitemap but not indexable or not 200: 1" in out and "(noindex)" in out
    assert "Non-200 (not redirects): 1" in out and "/gone/" in out
    assert "Raw HTML under 50 words or with no links" in out and "/contact/" in out   # the JS-built form page is thin in raw HTML
    assert "Templated metadata" in out
    rows = list(csv.DictReader((d / "crawl.csv").open(encoding="utf-8")))
    chain = [r for r in rows if r["url"].endswith("/old-services/")][0]
    assert chain["redirect_hops"] == "3" and chain["redirect_chain"].count(">") == 2, chain
    orphan = [r for r in rows if r["url"].endswith("/orphan/")][0]
    assert orphan["in_sitemap"] == "yes" and orphan["canonical_kind"] == "self" and orphan["depth"] == "1"


@test
def crawl_audit_rendered_diff_skips_without_browser():
    out, _ = crawl("site-wp-like", "--rendered", "--browser", str(tempdir() / "no-such-browser.exe"), expect=["Rendered diff skipped: no Chrome, Edge or Chromium found"])
    assert "Crawled" in out


@test
def crawl_audit_prospect_cap_and_delay():
    import time as _t
    t0 = _t.time()
    out, d = crawl("site-wp-like", "--prospect", "--max", "3", expect=["prospect mode", "stopped at the page cap of 3"])
    assert _t.time() - t0 >= 2.5, "prospect mode must wait at least one second between requests"
    assert len(list(csv.DictReader((d / "crawl.csv").open(encoding="utf-8")))) == 3


@test
def crawl_audit_resume():
    out_dir = tempdir() / "crawl"
    with FixtureServer("site-wp-like") as s:
        run_script("crawl_audit.py", s.base, "--out", out_dir, "--delay", "0", "--max", "3", expect=["stopped at the page cap of 3"])
        run_script("crawl_audit.py", s.base, "--out", out_dir, "--delay", "0", "--resume", expect=["Resuming: 3 URLs already crawled."])
    urls = [r["url"] for r in csv.DictReader((out_dir / "crawl.csv").open(encoding="utf-8"))]
    assert len(urls) > 3 and len(urls) == len(set(urls)), urls


@test
def crawl_audit_query_urls_and_traps():
    cal = "".join(f'<a href="/cal/{n}/">month {n}</a> ' for n in range(1, 31))
    qs = "".join(f'<a href="/shop/?color={n}">c{n}</a> ' for n in range(1, 16))
    files = {"index.html": mini_page("Home", "Welcome " * 40, cal + qs + '<a href="/page.html?utm_source=x&gclid=1">tracked</a>'), "page.html": mini_page("Tracked page", "Body " * 60)}
    files.update({f"cal/{n}/index.html": mini_page(f"Calendar {n}", "Event " * 60) for n in range(1, 31)})
    site = make_site(files)
    out, d = crawl(site, "--max-per-pattern", "5", expect=["Pattern cap hit", "/cal/{n}", "PARAMETER EXPLOSION", "Query-string URLs not crawled (reported only): 15"])
    urls = [r["url"] for r in csv.DictReader((d / "crawl.csv").open(encoding="utf-8"))]
    assert not any("?" in u for u in urls), "tracking parameters are stripped and real query URLs are not crawled"
    assert sum("/cal/" in u for u in urls) == 5 and any(u.endswith("/page.html") for u in urls)


@test
def crawl_audit_robots_own_group_and_retry():
    site = make_site({"robots.txt": "User-agent: *\nAllow: /\n\nUser-agent: ClintonSEO-audit\nDisallow: /private/\n",
                      "index.html": mini_page("Home", "Welcome " * 40, '<a href="/private/a.html">p</a> <a href="/slow/">s</a>'),
                      "private/a.html": mini_page("Private")},
                     routes={"/slow/": {"status": 429, "headers": {"Retry-After": "0"}, "body": "slow down"}})
    with FixtureServer(site) as s:
        out_dir = tempdir() / "c"
        out = run_script("crawl_audit.py", s.base, "--out", out_dir, "--delay", "0", expect=["Blocked by robots.txt (not fetched): 1", "429"])
        hits = [r for r in s.requests if r["path"] == "/slow/"]
    assert len(hits) == 3, f"429 should be retried twice, honouring Retry-After: {len(hits)} requests"


@test
def crawl_audit_extract():
    body = "Call (02) 9418 1234 or 1300 555 123. ABN 12 345 678 901. Licence No. 123456C."
    site = make_site({"index.html": mini_page("Home", body)})
    out, d = crawl(site, "--extract", "phone,abn,licence,suburb=Lane Cove", expect=["Extracted phone: 2 distinct", "Extracted abn: 1 distinct value(s): 12 345 678 901", "Extracted licence: 1"])
    run_script("crawl_audit.py", "http://127.0.0.1:1/", "--extract", "nonsense", rc=2, expect=["not a preset"])


@test
def crawl_audit_topic_check():
    out, _ = crawl("site-spam", "--topic-check", expect=["CHECK /casino/", "spam vocabulary", "different language"])
    assert "CHECK /services/" not in out, out
    out2, _ = crawl("site-wp-like", "--topic-check", expect=["no section stands out"])


@test
def location_gate_uniqueness_step():
    shared = "We provide fast reliable plumbing repairs for homes and small businesses with upfront pricing and a friendly licensed team every day of the week. " * 3
    clone_a = mini_page("Plumber Lane Cove", shared + "Serving Lane Cove.")
    clone_b = mini_page("Plumber Ryde", shared + "Serving Ryde.")
    unique_b = mini_page("Plumber Ryde", "Ryde Council requires a permit for work on stormwater pipes under the road verge, and our depot on Blaxland Road means most callouts reach you in 25 minutes. Last month we cleared a tree-root blockage in a 1960s brick home near Gladesville Bridge and relined a collapsed section under a driveway. Photos from that job are below.")
    d = tempdir() / "drafts"; d.mkdir()
    (d / "lane-cove.html").write_text(clone_a, encoding="utf-8"); (d / "ryde.html").write_text(clone_b, encoding="utf-8")
    out = run_script("content_overlap.py", d, "--all-pairs", expect=["uniqueness", "DUPLICATE TEXT"])
    import re as _re
    u = [int(x) for x in _re.search(r"uniqueness (\d+)% / (\d+)%", out).groups()]
    assert max(u) < 40, f"swapped-suburb clones should fail the 40% secondary target: {u}"
    (d / "ryde.html").write_text(unique_b, encoding="utf-8")
    out2 = run_script("content_overlap.py", d, "--all-pairs", expect=["uniqueness"])
    u2 = [int(x) for x in _re.search(r"uniqueness (\d+)% / (\d+)%", out2).groups()]
    assert min(u2) >= 60, f"a genuinely local page should pass the 60% primary target: {u2}"


@test
def gbp_score_normalisation():
    ex = ROOT / "examples" / "gbp-scorecard-example.csv"
    out = run_script("gbp_score.py", ex, "--type", "sab", expect=["Profile score: 56.5 / 100", "26 of 46 points over 23 applicable", "2 marked N/A", "Critical (fields 1-8): 12 of 14"])
    assert "Q&A" not in out.split("Missing")[1], "Q&A (NA) must not appear as a gap"
    # a storefront keeps field 4 and drops field 15; Q&A stays NA either way
    out2 = run_script("gbp_score.py", ex, "--type", "storefront")
    assert "applicable" in out2 and "Profile score" in out2
    bad = tempdir() / "bad.csv"; bad.write_text("number,field,score\n1,Primary category,3\n", encoding="utf-8")
    run_script("gbp_score.py", bad, rc=2, expect=["must be 0, 1, 2 or NA"])


@test
def gsc_regex_presets_and_envelope():
    q = tempdir() / "q.csv"
    q.write_text("Top queries,Clicks,Impressions,CTR,Position\nhow much does a plumber cost,5,100,5%,8\nplumber near me,3,80,3%,9\nbest emergency plumber in sydney cbd,1,50,2%,12\nace plumbing,9,20,45%,1\n", encoding="utf-8")
    out = run_script("gsc_opportunities.py", q, "--regex-preset", "questions", expect=["4 rows read", "1 after filters"])
    assert "how much" in out or "1 rows" in out
    run_script("gsc_opportunities.py", q, "--regex-preset", "long-tail", expect=["2 after filters"])
    run_script("gsc_opportunities.py", q, "--regex-preset", "commercial", "--exclude-regex", "(?i)ace", expect=["3 after filters"])
    run_script("gsc_opportunities.py", q, "--regex", "x" * 5000, rc=2, expect=["4,096"])
    run_script("gsc_opportunities.py", q, "--regex", "(", rc=2, expect=["bad include pattern"])


@test
def gsc_ai_share_is_a_subset_never_added():
    out = run_script("gsc_opportunities.py", GSC / "default-scope.json", "--mode", "ai-share", "--ai", GSC / "ai-scope.json",
                     expect=["AI share of impressions: 15.0%  (300 of 2000)", "never added to the default totals", "AI-visible with zero AI clicks: 1", "how much does a plumber cost", "position is not reported"])
    assert "1300" not in out and "1,300" not in out, "AI rows must not be added to default totals"
    run_script("gsc_opportunities.py", GSC / "default-scope.json", "--mode", "ai-share", "--ai", GSC / "ai-too-big.json", expect=["AI impressions exceed default"])
    run_script("gsc_opportunities.py", GSC / "default-scope.json", "--mode", "ai-share", rc=2, expect=["--ai"])


@test
def index_coverage_flags_findings():
    out = run_script("index_coverage.py", GSC / "inspect.json", "--sitemap-urls", GSC / "sitemap-urls.txt", "--money", GSC / "money.txt", rc=1,
                     expect=["3 URL(s) inspected of 4 in the sitemap list (1 not inspected)", "MONEY PAGE  https://example.test/hot-water/", "Crawled - currently not indexed",
                             "different canonical", "last crawled", "Money pages not yet inspected: 1", "Google's indexed version"])
    run_script("index_coverage.py", GSC / "api.json", rc=2, expect=["no inspection results"])


@test
def drop_triage_concentration_and_updates():
    out = run_script("drop_triage.py", GSC / "ui-percent.csv", GSC / "ui-low-ctr.csv", "--by", "query", "--after-start", "2026-12-01", "--after-end", "2026-12-20",
                     expect=["Clicks 59 -> 5", "Biggest losers", "brandco plumbing", "account for 100% of the loss", "Google updates around the after period", "lead, not proof"])
    run_script("drop_triage.py", GSC / "api-page-query.json", GSC / "api-page-query.json", "--by", "device", rc=2, expect=["no device"])


@test
def gsc_snapshot_idempotent_and_envelope():
    out_dir = tempdir() / "arch"
    for _ in range(2):
        run_script("gsc_snapshot.py", GSC / "api-page-query.json", "--site", "client-a", "--month", "2026-11", "--kind", "page-query", "--out", out_dir,
                   expect=["Archived 5 page-query row(s)", "Coverage envelope"])
    files = sorted(p.name for p in (out_dir / "client-a" / "2026-11").iterdir())
    assert files == ["envelope.json", "page-query.csv"], files
    env = json.loads((out_dir / "client-a" / "2026-11" / "envelope.json").read_text(encoding="utf-8"))["page-query"]
    assert env["rows"] == 5 and env["possibly_truncated"] is False and len(env["source_sha256"]) == 64
    assert len((out_dir / "client-a" / "2026-11" / "page-query.csv").read_text(encoding="utf-8").splitlines()) == 6
    run_script("gsc_snapshot.py", GSC / "ui-1000.csv", "--site", "client-a", "--month", "2026-11", "--kind", "query", "--out", out_dir, "--ctr-format", "percent", expect=["POSSIBLY TRUNCATED"])
    run_script("gsc_snapshot.py", GSC / "api.json", "--site", "../x", "--month", "2026-11", "--kind", "query", rc=2, expect=["--site"])
    run_script("gsc_snapshot.py", GSC / "api.json", "--site", "a", "--month", "2026-13", "--kind", "query", rc=2, expect=["YYYY-MM"])


@test
def lead_register_maps_to_six_ga4_events():
    ref = (ROOT / "references" / "16-lead-tracking-and-attribution.md").read_text(encoding="utf-8")
    table = ref.split("## Lead register status to GA4 events")[1].split("## Limits")[0]
    rows = re.findall(r"^\| (\w+) \| (\w+_lead) \|", table, re.M)
    assert [e for _, e in rows] == ["generate_lead", "working_lead", "qualify_lead", "disqualify_lead", "close_convert_lead", "close_unconvert_lead"], rows
    header = (ROOT / "templates" / "lead-register.csv").read_text(encoding="utf-8").splitlines()[0].split(",")
    for col in ("status", "qualified", "won", "value", "quote_value_aud", "lost_reason", "how_heard"):
        assert col in header, col


@test
def ledger_refuses_over_cap():
    sys.path.insert(0, str(ROOT / "scripts"))
    import _common as c
    led = tempdir() / "ledger.csv"
    c.ledger_append("serpapi", "ABC", 225, month="2026-12", path=str(led))
    try:
        c.ledger_check("serpapi", 1, month="2026-12", path=str(led)); raise AssertionError("226th search was allowed")
    except c.LedgerError as e:
        assert "shared cap" in str(e)
    assert c.ledger_check("serpapi", 1, month="2027-01", path=str(led)) == 224
    try:
        c.ledger_check("serpapi", 20, month="2027-01", path=str(led), client="XYZ", clients=15); raise AssertionError("over share")
    except c.LedgerError as e:
        assert "share" in str(e)
    try:
        c.ledger_check("mystery", 1, path=str(led)); raise AssertionError("uncapped tool allowed")
    except c.LedgerError:
        pass


@test
def title_rewrite_check_flags_rewrite():
    fx = FIXTURES / "docs2"
    out_file = tempdir() / "rewrites.csv"
    run_script("title_rewrite_check.py", fx / "crawl.csv", fx / "serp.csv", "--out", out_file,
               expect=["title rewritten 1, brand only 1, truncated 1, same 1", "REWRITTEN https://www.example.com.au/hot-water",
                       "SERP URLs not in the crawl (not checked): 1", "meta description used 1"],
               expect_not=["REWRITTEN https://www.example.com.au/gas", "REWRITTEN https://example.com.au/drains"])
    rows = list(csv.DictReader(out_file.open(encoding="utf-8")))
    assert [r["title_status"] for r in rows] == ["brand", "rewritten", "same", "truncated"], rows


@test
def title_rewrite_check_bad_input():
    d = tempdir()
    (d / "x.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    run_script("title_rewrite_check.py", d / "x.csv", d / "x.csv", rc=2, expect=["lacks columns"])
    run_script("title_rewrite_check.py", d / "none.csv", d / "x.csv", rc=2, expect=["error:"])


@test
def jsonld_job_and_event_snippets():
    text = (ROOT / "templates" / "jsonld-snippets.html").read_text(encoding="utf-8")
    blocks = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)]
    by_type = {b["@type"]: b for b in blocks}
    for t, req in (("JobPosting", ["title", "description", "datePosted", "hiringOrganization", "jobLocation", "validThrough"]),
                   ("Event", ["name", "startDate", "location"]), ("WebSite", ["name", "url"])):
        assert not [k for k in req if k not in by_type[t]], (t, by_type[t])
    page = tempdir() / "p.html"
    page.write_text("".join(f'<script type="application/ld+json">{json.dumps(by_type[t])}</script>' for t in ("JobPosting", "Event", "WebSite")), encoding="utf-8")
    run_script("schema_validate.py", page, expect=[": OK"], expect_not=["missing", "does not parse"])


@test
def web_vitals_snippet_sends_to_gtag():
    if not have("node"):
        skip("node not installed")
    js = r"""
const fs = require('fs'), vm = require('vm');
const code = fs.readFileSync(process.argv[1], 'utf8');
const lib = {};
for (const [fn, name] of [['onLCP','LCP'], ['onINP','INP'], ['onCLS','CLS']])
  lib[fn] = cb => cb({name, value: 5, delta: 2, id: 'v5-' + name, rating: 'good', attribution: {interactionTarget: 'button#go'}});
for (const preloaded of [true, false]) {
  const sent = [], win = {gtag: (...a) => sent.push(a)};
  if (preloaded) win.webVitals = lib;
  const document = {createElement: () => ({}), head: {appendChild: s => {
    if (!/web-vitals@5\/dist\/web-vitals\.attribution\.iife\.js$/.test(s.src)) throw new Error('src ' + s.src);
    win.webVitals = lib; s.onload(); }}};
  vm.runInNewContext(code, {window: win, document});
  const names = sent.map(a => a[1]).join();
  if (names !== 'LCP,INP,CLS') throw new Error('events ' + names);
  const p = sent[1][2];
  if (sent[1][0] !== 'event' || p.value !== 2 || p.metric_value !== 5 || p.metric_id !== 'v5-INP' || p.debug_target !== 'button#go') throw new Error(JSON.stringify(p));
}
console.log('OK');
"""
    r = subprocess.run(["node", "-e", js, str(ROOT / "tracking" / "snippets" / "web-vitals.js")], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and "OK" in r.stdout, r.stdout + r.stderr


@test
def local_geo_grid_points_and_urls():
    d = tempdir()
    run_script("geo_grid.py", "generate", "--lat", "-33.815", "--lng", "151.1668", "--radius", "5", "--size", "3", "--keyword", "blocked drain", "--out", d / "g.csv", expect=["9 points", "A sample, not a full rank tracker"])
    rows = list(csv.DictReader((d / "g.csv").open(encoding="utf-8")))
    at = {(r["row"], r["col"]): (float(r["lat"]), float(r["lng"])) for r in rows}
    assert len(rows) == 9 and at[("1", "1")] == (-33.815, 151.1668)
    # 5 km north is 5/111.32 degrees; 5 km east at this latitude is 0.05406 degrees
    assert abs(at[("0", "1")][0] - -33.770084) < 2e-6 and abs(at[("1", "2")][1] - 151.220861) < 2e-5, at
    assert rows[0]["url"].startswith("https://www.google.com/maps/search/blocked%20drain/@-33.7700")
    header = (ROOT / "templates" / "geo-grid-log.csv").read_text(encoding="utf-8").strip()
    assert header == (d / "g.csv").read_text(encoding="utf-8").splitlines()[0]
    run_script("geo_grid.py", "generate", "--lat", "0", "--lng", "0", "--size", "15", "--keyword", "x", rc=2, expect=["3 to 13"])
    run_script("geo_grid.py", "score", d / "g.csv", rc=2, expect=["no positions filled in"])


@test
def local_geo_grid_metrics():
    fx = FIXTURES / "local" / "grid.csv"
    out = run_script("geo_grid.py", "score", fx, expect=["SoLV: 44.4% (4 of 9", "ARP: 4.75 over 8 found", "ATRP: 6.56", "Visibility score: 15 of 27", "Worst quadrant: NE (average 21.00"])
    assert "  1   2   -" in out, out
    run_script("geo_grid.py", "score", "--import", fx, expect=["SoLV: 44.4%"])
    d = tempdir()
    (d / "other.csv").write_text("Latitude,Longitude,Rank\n-33.77,151.11,1\n-33.86,151.22,20+\n-33.77,151.22,\n", encoding="utf-8")
    run_script("geo_grid.py", "score", "--import", d / "other.csv", expect=["INCOMPLETE: 1 of 3", "SoLV: 50.0%", "ATRP: 11.00"])
    (d / "bad.csv").write_text("lat,lng,position\n-33.7,151.1,first\n", encoding="utf-8")
    run_script("geo_grid.py", "score", d / "bad.csv", rc=2, expect=["line 2"])


@test
def local_nap_compare():
    d = tempdir()
    out = run_script("nap_compare.py", FIXTURES / "local" / "nap.csv", "--out", d / "out.csv",
                     expect=["Google: matches", "OSM: matches  [not compared: address]", "Bing Places: MISMATCH (Critical)", "Apple Business: MISMATCH (High)",
                             "Medium: phone", "Critical 1, High 1, Medium 1"])
    rows = list(csv.DictReader((d / "out.csv").open(encoding="utf-8")))
    assert rows[1]["matches_canonical"] == "yes" and rows[2]["mismatch_severity"] == "Critical"
    pair = "source,name,address,phone\ncanonical,A,\"Unit 2, 10 Smith St\",1300 000 000\nx,A,2/10 Smith Street,+61 1300 000 000\ny,A,\"U2/10 Smith St.\",1300000000\n"
    (d / "pair.csv").write_text(pair, encoding="utf-8")
    run_script("nap_compare.py", d / "pair.csv", expect=["x: matches", "y: matches", "Critical 0, High 0, Medium 0"])
    (d / "none.csv").write_text("source,name,address,phone\nx,A,B,1\n", encoding="utf-8")
    run_script("nap_compare.py", d / "none.csv", rc=2, expect=["canonical"])


@test
def local_review_velocity():
    fx = FIXTURES / "local" / "reviews.csv"
    run_script("review_velocity.py", fx, "--today", "2026-12-22", expect=["client: 2 review(s), 0.33 a month, reply rate 50%", "Alpha: 6 review(s), 1.00 a month, reply rate 83%",
               "Beta: 3 review(s), 0.50 a month, reply rate not recorded", "top 3 competitor(s): 0.50 a month. Gap: 0.17 a month behind", "Soft prompt"])
    run_script("review_velocity.py", ROOT / "templates" / "review-tracker.csv", rc=2, expect=["no dated reviews"])


@test
def local_osm_refusals():
    tag = ["--tag", "craft=plumber", "--lat", "-33.815", "--lng", "151.1668"]
    run_script("osm_competitors.py", *tag, rc=2, expect=["--endpoint is required"])
    run_script("osm_competitors.py", "--endpoint", "http://127.0.0.1:9/api/interpreter", "--geocoder", "https://nominatim.openstreetmap.org",
               "--place", "Lane Cove", "--tag", "craft=plumber", "--schedule", rc=2, expect=["no scheduled or recurring use"])
    run_script("osm_competitors.py", "--endpoint", "http://127.0.0.1:9/x", "--tag", 'a="];', "--lat", "0", "--lng", "0", rc=2, expect=["--tag"])


@test
def local_osm_query_and_cache():
    d = tempdir()
    with FixtureServer("local/osm") as s:
        args = ["--endpoint", s.url("/api/interpreter"), "--geocoder", s.base, "--place", "Lane Cove NSW", "--tag", "craft=plumber", "--cache-dir", d / "cache", "--out", d / "c.csv"]
        out = run_script("osm_competitors.py", *args, expect=["2 named business(es)", "OpenStreetMap contributors, ODbL", "no reviews"])
        run_script("osm_competitors.py", *args, expect=["cached result", "2 named business(es)"])
        assert [r["method"] for r in s.requests] == ["GET", "POST"], "the second run must come from the cache"
        assert "ClintonSEO-osm" in s.requests[0]["headers"]["User-Agent"] and "around%3A5000" in s.requests[1]["body"]
        run_script("osm_competitors.py", "--endpoint", s.url("/busy"), "--tag", "craft=plumber", "--lat", "0", "--lng", "0", "--cache-dir", d / "cache", rc=1, expect=["HTTP 429"])
    rows = list(csv.DictReader((d / "c.csv").open(encoding="utf-8")))
    assert rows[0]["name"] == "'=Example Near Plumbing" and rows[1]["phone"] == "+61 2 9000 0000", rows


HEADS = ["GBP categories", "Schema subtype", "Page set", "Buyer question patterns", "Lead qualifier fields", "Seasonality",
         "Directories, registers and associations", "Review platforms", "Google free surfaces", "Social platforms",
         "Compliance", "Do not say", "Review requests"]
SLUGS = ["accounting", "automotive", "beauty-wellness", "childcare", "cleaning", "construction", "ecommerce", "education-tutoring",
         "engineering", "finance", "healthcare", "hospitality", "landscaping", "legal", "manufacturing", "msp-it-services", "ndis-providers",
         "pest-control", "real-estate", "removalists", "trades", "veterinary"]


def industry_sections():
    out = {}
    for f in (ROOT / "playbooks" / "industries").glob("*.md"):
        if f.name == "README.md":
            continue
        parts = re.split(r"(?m)^## (.+?)\s*$", f.read_text(encoding="utf-8"))
        out[f.stem] = dict(zip(parts[1::2], parts[2::2]))
    return out


@test
def cr10_industry_playbook_headings():
    books = industry_sections()
    assert set(SLUGS) <= set(books), f"missing playbooks {sorted(set(SLUGS) - set(books))}"
    readme = (ROOT / "playbooks" / "industries" / "README.md").read_text(encoding="utf-8")
    for slug, sec in books.items():
        missing = [h for h in HEADS if not sec.get(h, "").strip()]
        assert not missing, f"CR-10: {slug} missing or empty {missing}"
        assert f"({slug}.md)" in readme, f"{slug} not listed in README"
        assert len(re.findall(r"(?m)^\d+\. ", sec["Buyer question patterns"])) == 10, f"{slug}: needs 10 buyer questions"


@test
def cr40_no_compliance_stub():
    for slug, sec in industry_sections().items():
        c = sec.get("Compliance", "")
        assert len(re.findall(r"(?m)^- ", c)) >= 2 and "references/23" in c, f"CR-40: {slug} has a compliance stub"


@test
def docs1_references_and_templates():
    for n in ("25-links-and-digital-pr", "26-site-migration", "27-security-and-recovery"):
        lines = (ROOT / "references" / f"{n}.md").read_text(encoding="utf-8").splitlines()
        assert len(lines) <= 400 and (len(lines) <= 100 or any(x.startswith("Contents:") for x in lines[:6])), n
    names = ["expert-profile.md", "outreach-templates.md", "migration-runbook.md", "manual-action-lookup.md",
             "traffic-drop-triage.md", "reconsideration-request.md", "link-prospects.csv", "journalist-response-log.csv"]
    for n in names:
        t = (ROOT / "templates" / n).read_text(encoding="utf-8")
        assert chr(0x2013) not in t and chr(0x2014) not in t, n
    head = next(csv.reader((ROOT / "templates" / "link-prospects.csv").read_text(encoding="utf-8").splitlines()))
    assert {"status", "follow_up_due", "link_type_wanted"} <= set(head), head
    out = (ROOT / "templates" / "outreach-templates.md").read_text(encoding="utf-8")
    assert out.count("[sign-off block]") == 5, "each template keeps the sender and opt-out block"
    order = (ROOT / "templates" / "traffic-drop-triage.md").read_text(encoding="utf-8")
    at = [order.index(k) for k in ("tracking break", "Technical?", "Manual action", "Seasonality", "AI Overview change", "Core update?")]
    assert at == sorted(at), at


@test
def check_copy_claims_need_a_source():
    out = run_script("check_copy.py", "--claims", PAGES / "claims.html", rc=1,
                     expect=["(statistic): '90%'", "(authority): 'According to'", "(superlative): 'the best'", "(dollar amount): '$2,400'"])
    assert "'40%'" not in out and "'12%'" not in out, out


@test
def check_copy_unicode_fix_keeps_emoji_and_scripts():
    d = tempdir()
    family = "\U0001F468\u200d\U0001F469\u200d\U0001F467"
    keep = family + " \u2764\ufe0f\u200d\U0001F525 1\ufe0f\u20e3 \U0001F3F4\U000E0067\U000E0062\U000E007F \u0645\u06cc\u200c\u062e"
    f = d / "a.md"
    f.write_bytes(("ze\u200bro\u00a0width\u200e a\u200d b \U000E0041x\r\n" + keep + "\r\n").encode("utf-8"))
    run_script("check_copy.py", "--unicode", f, rc=1, expect=["zero-width space x1", "exotic space x1", "zero-width joiner x1", "unicode tag character x1"])
    run_script("check_copy.py", "--fix", f, rc=0, expect=["1 fixed"])
    assert f.read_bytes() == ("zero width a b x\r\n" + keep + "\r\n").encode("utf-8"), f.read_bytes()
    (d / "bad.txt").write_bytes(b"caf\xe9\xe2\x80\x8b")
    run_script("check_copy.py", "--fix", d / "bad.txt", rc=1, expect=["not valid UTF-8"])
    assert (d / "bad.txt").read_bytes() == b"caf\xe9\xe2\x80\x8b"


@test
def check_copy_phrases_swaps_listed_only():
    d = tempdir()
    f = d / "a.html"
    f.write_text('<title>t</title><h1>h</h1><p class="cutting-edge">Cutting-edge tools. We delve into drains.</p><a href="/cutting-edge/">x</a>', encoding="utf-8")
    run_script("check_copy.py", "--phrases", "--fix", f, rc=None, expect=["'delve into' -> 'explore'"])
    t = f.read_text(encoding="utf-8")
    assert "Modern tools. We explore drains." in t and 'class="cutting-edge"' in t and 'href="/cutting-edge/"' in t, t


@test
def check_copy_readability_matches_stored_scores():
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_copy
    d = PAGES / "readability"
    expected = json.loads((d / "expected.json").read_text(encoding="utf-8"))
    for name, want in expected.items():
        got = check_copy.readability((d / name).read_text(encoding="utf-8"), ".txt")
        for k, v in want.items():
            assert round(got[k], 1) == v, (name, k, got[k], v)
    # hand-counted syllables for three sentences
    for text, n in (("We fix blocked drains", 4), ("Our licensed plumbers arrive the same day", 10), ("Call us before water damages your kitchen", 12)):
        assert sum(check_copy.syllables(w) for w in text.split()) == n, text
    run_script("check_copy.py", "--readability", "--industry", "trades", d / "legal.txt", rc=0, expect=["approximate", "above the guide"])


@test
def html_check_images():
    run_script("html_check.py", PAGES / "images.html", rc=1,
               expect=["img missing alt: /hero.jpg", "width/height (layout shift): /two.jpg", "likely LCP image is lazy-loaded: /hero.jpg",
                       "hint:", "fetchpriority", 'without loading="lazy"', 'without decoding="async"'])
    run_script("html_check.py", PAGES / "images-good.html", rc=0, expect_not=["hint:", "img "])


@test
def conversion_check_privacy_consent_and_price():
    run_script("conversion_check.py", PAGES / "form-bad.html",
               expect=["no privacy policy link near the form", "no collection notice", "pre-ticked", "no captcha or honeypot",
                       "How did you hear", "no tap-to-call", "no total", "run with --rendered"])
    run_script("conversion_check.py", PAGES / "form-good.html",
               expect_not=["privacy policy link", "collection notice", "pre-ticked", "opt-in", "honeypot", "How did you hear", "no total", "tap-to-call", "form 2"])
    run_script("conversion_check.py", "--rendered", "--browser", "no-such-browser", PAGES / "form-good.html", rc=0, expect=["form-good.html"])


@test
def bot_log_counts_and_unverified():
    import contextlib, gzip, io, socket
    sys.path.insert(0, str(ROOT / "scripts"))
    import bot_log_check as b
    log = PAGES / "bot" / "access.log"

    def reverse(ip):
        if ip == "192.0.2.10":
            return ("crawl-192-0-2-10.googlebot.com", [], [ip])
        if ip == "192.0.2.20":
            return ("msnbot-192-0-2-20.search.msn.com", [], [ip])
        raise socket.herror("no name")

    d = tempdir()
    (d / "money.txt").write_text("https://example.com.au/services/\n/contact/\n/never/\n", encoding="utf-8")
    (d / "a.log.gz").write_bytes(gzip.compress(log.read_bytes()))
    old = socket.gethostbyaddr, socket.getaddrinfo
    socket.gethostbyaddr = reverse
    socket.getaddrinfo = lambda host, port: [(0, 0, 0, "", ("192.0.2.10" if "googlebot" in host else "192.0.2.20", 0))]
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert b.main([str(d / "a.log.gz"), "--money", str(d / "money.txt")]) == 0
    finally:
        socket.gethostbyaddr, socket.getaddrinfo = old
    out = out.getvalue()
    for s in ("8 lines, 1 not in combined format",
              "Googlebot: 2 (1 unverified, 1 verified)", "Bingbot: 1 (1 verified)", "GPTBot: 1", "ClaudeBot: 1", "Claude-SearchBot: 1",
              "unverified Googlebot from 192.0.2.66", "403  GPTBot", "500  ClaudeBot",
              "FLAG never crawled by any listed bot: /contact", "FLAG never crawled by any listed bot: /never"):
        assert s in out, (s, out)
    run_script("bot_log_check.py", log, "--no-dns", rc=0, expect=["Googlebot: 2 (2 not checked)"])


@test
def wayback_urls_merges_pages():
    sys.path.insert(0, str(ROOT / "scripts"))
    import wayback_urls as w
    head = ["original", "statuscode", "timestamp"]
    pages = [[head, ["https://e.com.au/a", "200", "2020"], [], ["KEY1"]],
             [head, ["https://e.com.au/a", "200", "2021"], ["https://e.com.au/b", "404", "2021"]]]
    seen, waits = [], []

    def fetch(url, timeout=0, limit=0):
        seen.append(url)
        if len(seen) == 1:
            return 503, b""
        return 200, json.dumps(pages[1 if "resumeKey=KEY1" in url else 0]).encode()

    rows, complete = w.collect("e.com.au", fetch=fetch, sleep=waits.append)
    assert complete and [r["original"] for r in rows] == ["https://e.com.au/a", "https://e.com.au/b"], rows
    assert rows[0]["timestamp"] == "2020" and len(seen) == 3 and waits == [2.0, 1.5], (seen, waits)
    assert "collapse=urlkey" in seen[0] and w.CDX.startswith("https://")
    d = tempdir()
    with FixtureServer(make_site({"x": "x"}, {"/cdx": {"body": json.dumps(pages[1])}})) as s:
        run_script("wayback_urls.py", "https://e.com.au/", "--cdx", s.url("/cdx"), "--out", d / "w.csv", rc=0, expect=["2 URL(s)"])


@test
def redirect_map_proposes_and_passes_redirect_check():
    d = tempdir()
    (d / "old.csv").write_text("url,title\n/,Home\n/old-services/blocked-drains.html,Blocked drains\n/hot-water-repair,Hot water repairs | Acme\n"
                               "/zzz-promo-2019,Winter promo\n/?p=12,Old\n/about,About\nhttps://other.example/x,Other\n", encoding="utf-8")
    (d / "new.csv").write_text("url,title,status\nhttps://e.com.au/,Home,200\nhttps://e.com.au/blocked-drains/,Blocked drains,200\n"
                               "https://e.com.au/hot-water-repairs/,Hot water repairs | Acme,200\nhttps://e.com.au/about/,About,200\n", encoding="utf-8")
    run_script("redirect_map.py", "--old", d / "old.csv", "--new", d / "new.csv", "--host", "e.com.au", "--out", d / "map.csv",
               "--htaccess", d / "h.txt", "--rules", d / "rules.csv", rc=0, expect=["REVIEW /zzz-promo-2019", "REVIEW /?p=12"])
    with open(d / "map.csv", newline="", encoding="utf-8") as f:
        rows = {r["old_url"]: r for r in csv.DictReader(f)}
    assert rows["/old-services/blocked-drains.html"]["new_url"] == "/blocked-drains/", rows
    assert rows["/hot-water-repair"]["new_url"] == "/hot-water-repairs/", rows
    assert rows["/zzz-promo-2019"]["action"] == "review" and not rows["/zzz-promo-2019"]["new_url"] and "/x" not in rows
    assert all(r["new_url"] != "/" for o, r in rows.items() if o != "/")
    text = (d / "h.txt").read_text(encoding="utf-8")
    assert "PROPOSED" in text
    # turn the .htaccess lines into server routes, then check them like a live site
    with open(d / "rules.csv", newline="", encoding="utf-8") as f:
        olds = [r["old_path"] for r in csv.DictReader(f)]
    routes = {}
    for pat, new in re.findall(r'RedirectMatch 301 "([^"]+)" "([^"]+)"', text):
        assert not re.match(pat, new), ("loop", pat, new)
        for o in olds:
            if re.match(pat, o):
                routes[o] = {"status": 301, "location": new}
        routes[new] = {"body": "ok"}
    assert len(olds) == 3 and all(o in routes for o in olds), (olds, routes)
    with FixtureServer(make_site({"x": "x"}, routes)) as s:
        run_script("redirect_check.py", s.base, d / "rules.csv", rc=0, expect=["OK"], expect_not=["BAD"])
    (d / "approved.csv").write_text("old_url,new_url,approved\n/hot-water-repair,/hot-water-repairs/,yes\n/about,/about/,\n", encoding="utf-8")
    run_script("redirect_map.py", "--from-map", d / "approved.csv", "--htaccess", d / "a.txt", rc=0, expect=["1 approved"])
    a = (d / "a.txt").read_text(encoding="utf-8")
    assert "hot-water-repair" in a and "/about" not in a and "PROPOSED" not in a


def _data_site(files, routes=None):
    return make_site(files, routes)


def _data_write(folder, name, text):
    p = folder / name
    p.write_text(text, encoding="utf-8")
    return p


@test
def link_verify_rel_anchor_and_missing():
    site = _data_site({
        "a.html": '<a href="https://www.example.com.au/x" rel="sponsored nofollow">Example <b>Plumbing</b></a>',
        "b.html": '<a href="https://notexample.com.au/">other</a>'})
    out = tempdir() / "r.csv"
    with FixtureServer(site) as s:
        run_script("link_verify.py", "--target", "example.com.au", "--delay", "0", s.url("/a.html"), s.url("/b.html"), s.url("/gone"),
                   "--out", out, rc=1, expect=["anchor='Example Plumbing'", "rel=sponsored nofollow  follow=no", "MISSING", "UNREACHABLE", "1 with a link, 2 missing"])
    assert len(list(csv.DictReader(out.open(encoding="utf-8")))) == 3


@test
def mentions_check_lists_unlinked():
    site = _data_site({
        "linked.html": '<p>Example Plumbing</p><a href="https://example.com.au/">site</a>',
        "unlinked.html": "<p>We used Example Plumbing last week.</p>",
        "none.html": "<p>Nothing here.</p>"})
    d = tempdir()
    with FixtureServer(site) as s:
        lst = _data_write(d, "m.txt", "\n".join(s.url(p) for p in ("/linked.html", "/unlinked.html", "/none.html")))
        run_script("mentions_check.py", "--domain", "example.com.au", "--brand", "Example Plumbing", "--list", lst, "--delay", "0",
                   "--out", d / "u.csv", expect=["UNLINKED: 1", "LINKED: 1", "NO MENTION FOUND: 1"])
    text = (d / "u.csv").read_text(encoding="utf-8")
    assert "unlinked.html" in text and "none.html" not in text


@test
def links_merge_normalises_and_flags():
    d = tempdir()
    gsc = _data_write(d, "gsc.csv", "Linking page,Anchor text\nhttps://blog.example.org.au/a,cheap plumber sydney\nhttps://example.org.au/b,Example Plumbing\n")
    bing = _data_write(d, "bing.csv", "SourceUrl,AnchorText\nhttps://www.example.org.au/c,x\nhttps://news.example.net/d,best local tradie\n")
    run_script("links_merge.py", f"gsc:{gsc}", f"bing:{bing}", "--money", "cheap plumber", "--brand", "Example Plumbing", "--out", d / "m.csv",
               expect=["2 linking domain(s)", "1 with anchor flags"])
    rows = {r["domain"]: r for r in csv.DictReader((d / "m.csv").open(encoding="utf-8"))}
    assert rows["example.org.au"]["sources"] == "bing gsc" and rows["example.org.au"]["links"] == "3"
    assert rows["example.org.au"]["flags"] == "money-anchor" and rows["example.net"]["flags"] == ""


@test
def disavow_build_preserves_and_rejects():
    d = tempdir()
    old = _data_write(d, "old.txt", "# earlier note\ndomain:bad.example\nhttp://spam.example/page\n")
    ok = _data_write(d, "ok.csv", "entry,decision,reason\ndomain:worse.example,disavow,paid network\nhttp://bad.example/x,disavow,covered\ndomain:fine.example,keep,real\n")
    run_script("disavow_build.py", ok, "--existing", old, "--out", d / "new.txt", "--date", "2026-12-22", expect=["1 new entry"])
    text = (d / "new.txt").read_text(encoding="utf-8")
    assert text.startswith("# earlier note\ndomain:bad.example\nhttp://spam.example/page\n"), text
    assert "# Added 2026-12-22: paid network\ndomain:worse.example\n" in text and "fine.example" not in text and "bad.example/x" not in text
    url = "http://long.example/" + "a" * (2049 - len("http://long.example/"))
    assert len(url) == 2049
    long = _data_write(d, "long.csv", f"entry,decision,reason\n{url},disavow,x\ndomain:ex.example/path,disavow,y\n")
    run_script("disavow_build.py", long, "--existing", old, "--out", d / "no.txt", rc=2, expect=["2049 characters", "no scheme, port or path"])
    assert not (d / "no.txt").exists()


@test
def indexnow_batches_25000_and_hides_key():
    d = tempdir()
    lst = _data_write(d, "u.txt", "".join(f"https://example.com.au/p{i}\n" for i in range(25000)) + "https://other.example/x\n")
    with FixtureServer("site-static") as s:
        run_script("indexnow.py", "example.com.au", "-", "--urls-file", lst, env={"INDEXNOW_ENDPOINT": s.url("/indexnow"), "INDEXNOW_KEY": "secretkey123"},
                   expect=["POST 3/3: 5000 URL(s): HTTP 200", "not on example.com.au"], expect_not=["secretkey123"])
        posts = [json.loads(r["body"]) for r in s.requests if r["method"] == "POST"]
    assert [len(p["urlList"]) for p in posts] == [10000, 10000, 5000]
    run_script("indexnow.py", "example.com.au", "secretkey123", "https://example.com.au/a", "--dry-run", expect=["DRY RUN: 1 URL(s)"], expect_not=["secretkey123"])


@test
def indexnow_explains_status_codes():
    for code, words in ((202, "key check still pending"), (403, "key file was not found"), (422, "do not belong to the host")):
        site = _data_site({"index.html": "x"}, {"/indexnow": {"status": code, "body": "secretkey123"}})
        with FixtureServer(site) as s:
            run_script("indexnow.py", "example.com.au", "secretkey123", "https://example.com.au/a", rc=0 if code == 202 else 1,
                       env={"INDEXNOW_ENDPOINT": s.url("/indexnow")}, expect=[words], expect_not=["secretkey123"])


@test
def indexnow_sends_only_changed_indexable_urls():
    site = _data_site({"good.html": '<link rel="canonical" href="/good.html">', "hidden.html": '<meta name="robots" content="noindex">',
                       "other.html": '<link rel="canonical" href="/good.html">', "same.html": "x"})
    d = tempdir()
    with FixtureServer(site) as s:
        host = s.base.split("//")[1]
        names = ("/good.html", "/hidden.html", "/other.html", "/same.html", "/gone.html")
        before = _data_write(d, "b.json", json.dumps({s.url(n): {"title": "old" if n != "/same.html" else "new"} for n in names}))
        after = _data_write(d, "a.json", json.dumps({s.url(n): {"title": "new"} for n in names}))
        run_script("indexnow.py", host, "secretkey123", "--diff", before, after, "--dry-run",
                   expect=["DRY RUN: 1 URL(s)", "noindex", "canonical points elsewhere", "status 404"], expect_not=["same.html"])


@test
def bing_wmt_mocked_and_key_hidden():
    link = {"d": {"__type": "x", "Details": [{"__type": "y", "AnchorText": "plumber", "Url": "https://news.example/a"}], "TotalPages": 1}}
    site = _data_site({"index.html": "x"}, {"/api/GetUrlLinks": {"body": json.dumps(link)},
                                            "/api/GetQueryStats": {"status": 400, "body": '{"ErrorCode":3,"Message":"InvalidApiKey bingsecret99"}'}})
    d = tempdir()
    with FixtureServer(site) as s:
        env = {"BING_WEBMASTER_API_KEY": "bingsecret99", "BING_WMT_ENDPOINT": s.url("/api/"), "CLINTON_SEO_LEDGER": str(d / "l.csv")}
        run_script("bing_wmt.py", "links", "https://example.com.au/", "--url", "https://example.com.au/a", "--out", d / "links.csv", env=env,
                   expect=["1 row(s) written"], expect_not=["bingsecret99"])
        run_script("bing_wmt.py", "queries", "https://example.com.au/", env=env, rc=1, expect=["InvalidApiKey"], expect_not=["bingsecret99"])
        assert "apikey=bingsecret99" in s.requests[0]["path"]
    assert "plumber,https://news.example/a" in (d / "links.csv").read_text(encoding="utf-8")
    assert "bing_wmt" in (d / "l.csv").read_text(encoding="utf-8")


@test
def lead_report_currency_ai_spam_reconcile():
    d = tempdir()
    reg = _data_write(d, "r.csv", "date,channel,landing_page,type,status,qualified,won,value,how_heard,lost_reason\n"
                      "2026-12-01,organic,/a,form,won,,,500,ChatGPT,\n2026-12-02,ai assistant,/a,call,new,,,,,\n2026-12-03,organic,/a,form,spam,,,,,\n")
    run_script("lead_report.py", reg, "--currency", "NZD", "--ga4-leads", "4", "--gbp-calls", "7",
               expect=["Enquiries           : 2", "NZD 500", "Spam excluded       : 1", "AI ASSISTANT SEGMENT", "enq 2", "register minus GA4: -2", "call clicks       : 7  (calls in register: 1"])


@test
def lead_to_ga4_dry_run_and_mocked_send():
    d = tempdir()
    reg = _data_write(d, "r.csv", "lead_id,ga4_client_id,status,value,quote_value_aud,notes\n"
                      "L1,GA1.1.123456789.1700000000,won,900,,Pat Citizen 0400 000 000 pat@example.com\n"
                      "L2,123456780.1700000001,qualified,,300,\nL3,pat@example.com,qualified,,,\nL4,123456781.1700000002,new,,,\n")
    run_script("lead_to_ga4.py", reg, "--measurement-id", "G-TEST", expect=["DRY RUN: 2 event(s)", "close_convert_lead", "qualify_lead", "no usable ga4_client_id"],
               expect_not=["pat@example.com", "Citizen", "0400 000 000"])
    with FixtureServer("site-static") as s:
        env = {"GA4_API_SECRET": "ga4secret99", "GA4_MP_ENDPOINT": s.base}
        args = ["lead_to_ga4.py", reg, "--measurement-id", "G-TEST", "--send", "--log", d / "sent.csv"]
        run_script(*args, env=env, expect=["L1 close_convert_lead: HTTP 200"], expect_not=["ga4secret99"])
        run_script(*args, env=env)
        posts = [r for r in s.requests if r["method"] == "POST"]
    assert len(posts) == 2, "the log must stop a second send"
    body = json.loads(posts[0]["body"])
    assert body["client_id"] == "123456789.1700000000" and body["events"][0]["params"] == {"value": 900.0, "currency": "AUD"}


@test
def clarity_snapshot_mocked_and_capped():
    data = [{"metricName": "Traffic", "information": [{"totalSessionCount": "5", "URL": "/a"}]}]
    site = _data_site({"index.html": "x"}, {"/clarity": {"body": json.dumps(data)}})
    d = tempdir()
    with FixtureServer(site) as s:
        env = {"CLARITY_API_TOKEN": "claritysecret", "CLARITY_ENDPOINT": s.url("/clarity"), "CLINTON_SEO_LEDGER": str(d / "l.csv")}
        args = ["clarity_snapshot.py", "--project", "p1", "--out", d / "c.csv"]
        run_script(*args, env=env, expect=["8 value(s) appended"], expect_not=["claritysecret"])
        run_script(*args, env=env, expect=["already saved today"])
        run_script(*args, "--days", "2", env=env)
        run_script(*args, "--days", "3", env=env, rc=2, expect=["would exceed the shared cap"])
        assert len(s.requests) == 8 and s.requests[0]["headers"]["Authorization"] == "Bearer claritysecret"
    run_script(*args, "--dims", "URL", "OS", "Device", "Source", "Medium", env=env, rc=2, expect=["at most 4"])


@test
def gbp_report_csv():
    d = tempdir()
    f = _data_write(d, "g.csv", "Date,Calls,Direction requests,Website clicks\n2026-11-30,1,2,3\n2026-12-01,4,5,6\n2026-12-02,1,1,1\n")
    run_script("gbp_report.py", f, "--out", d / "m.csv", expect=["2026-12", "call-button clicks"])
    rows = {r["month"]: r for r in csv.DictReader((d / "m.csv").open(encoding="utf-8"))}
    assert rows["2026-12"]["calls"] == "5" and rows["2026-12"]["directions"] == "6" and rows["2026-12"]["views"] == ""


@test
def monthly_report_year_on_year():
    d = tempdir()
    for i in range(18):
        n = 2025 * 12 + 6 + i    # 2025-07 to 2026-12
        folder = d / "arch" / "ex" / f"{n // 12}-{n % 12 + 1:02d}"
        folder.mkdir(parents=True)
        _data_write(folder, "device.csv", f"device,clicks,impressions,ctr,position\nMOBILE,{100 + i},1000,0.1,8\n")
    reg = _data_write(d, "r.csv", "date,channel,landing_page,status,qualified,won,value\n2025-12-05,organic,/a,new,,,\n2026-11-02,organic,/a,new,,,\n2026-12-01,organic,/a,won,yes,yes,100\n")
    run_script("monthly_report.py", "--business", "Example Plumbing", "--month", "2026-12", "--register", reg, "--gsc-archive", d / "arch", "--site", "ex",
               "--out", d / "report.md", expect=["Wrote"])
    text = (d / "report.md").read_text(encoding="utf-8")
    assert "{{" not in text and not re.search(r"\[[A-Za-z][^\]]*\](?!\()", text), text
    assert "Year on year:" in text and "117 in 2026-12 against 105 in 2025-12 (+11%)" in text, text
    assert text.index("## 2. Leads") < text.index("## 3. Traffic") < text.index("## 4. Rankings")
    assert (d / "report.svg").read_text(encoding="utf-8").startswith("<svg")


# ---------------- C5 drift and change impact ----------------
TECH = FIXTURES / "tech"


def _tech_drift(name):
    d = tempdir()
    page = d / "p.html"
    for stem, out in (("before", "a.json"), (name, "b.json")):
        page.write_text((TECH / f"{stem}.html").read_text(encoding="utf-8"), encoding="utf-8")
        run_script("seo_diff.py", "snap", page, "--out", d / out)
    return run_script("seo_diff.py", "diff", d / "a.json", d / "b.json")


@test
def tech_seo_diff_critical_rules():
    out = _tech_drift("after")
    for rule in (1, 2, 4, 5, 7):
        assert f"CRITICAL rule {rule}:" in out, out
    assert "WARNING rule 10" in out and "WARNING rule 13" in out
    out = _tech_drift("rewritten")
    for rule in (3, 6):
        assert f"CRITICAL rule {rule}:" in out, out
    assert "WARNING rule 14" in out


@test
def tech_seo_diff_status_speed_and_history():
    d = tempdir()
    with FixtureServer("tech") as s:
        ok = s.url("/before.html")
        run_script("seo_diff.py", "snap", ok, "--history", d / "h")
        s.httpd.routes["/before.html"] = {"status": 500, "body": "down"}
        run_script("seo_diff.py", "snap", ok, "--history", d / "h")
    run_script("seo_diff.py", "diff", "--history", d / "h", expect=["CRITICAL rule 8:"], expect_not=["rule 7"])
    base = {"status": 200, "perf": {"performance": 90, "field_lcp_ms": 2000, "field_inp_ms": 100, "cls": 0.0}}
    new = {"status": 200, "perf": {"performance": 79, "field_lcp_ms": 2500, "field_inp_ms": 110, "cls": 0.005}}
    (d / "a.json").write_text(json.dumps({"u": base}), encoding="utf-8")
    (d / "b.json").write_text(json.dumps({"u": new}), encoding="utf-8")
    run_script("seo_diff.py", "diff", d / "a.json", d / "b.json", expect=["rule 11", "LCP over 20% worse (field", "rule 12"], expect_not=["INP over", "CLS over"])


@test
def tech_seo_diff_refuses_truncated():
    d = tempdir()
    with FixtureServer("tech") as s:
        run_script("seo_diff.py", "snap", s.url("/cut"), "--out", d / "s.json", rc=2, expect=["REFUSED", "truncated", "No baseline written"])
        run_script("seo_diff.py", "snap", s.url("/unclosed.html"), "--out", d / "s.json", rc=2, expect=["cut off"])
        run_script("seo_diff.py", "snap", s.url("/gone"), "--out", d / "g.json")
    run_script("seo_diff.py", "snap", "http://127.0.0.1:9/x", "--out", d / "s.json", rc=2, expect=["REFUSED"])
    assert not (d / "s.json").exists()


@test
def tech_change_impact_known_effect():
    args = ("change_impact.py", TECH / "gsc-daily.csv", "--change-date", "2026-09-01", "--treated", "/treated", "--exclude", "/tiny")
    got = json.loads(run_script(*args, "--json"))
    again = json.loads(run_script(*args, "--json"))
    assert got == again, "same seed, same result"
    c = got["metrics"]["clicks"]
    assert c["ci_low"] <= 6 <= c["ci_high"], c          # the effect built into the data
    for key, want in (("effect", 5.8429), ("ci_low", 4.8357), ("ci_high", 6.8714)):
        assert round(c[key], 3) == round(want, 3), (key, c)
    assert c["verdict"] == "up" and got["metrics"]["position"]["verdict"] == "inconclusive"
    assert "/tiny" not in got["controls"]
    run_script(*args, expect=["only 5 control page(s)", "inconclusive"])
    run_script("change_impact.py", TECH / "gsc-daily.csv", "--change-date", "2026-09-30", "--treated", "/treated", rc=2, expect=["must cover"])


# ---------------- C6 field data ----------------
def _tech_google(scenario):
    """A tiny stand-in for the PageSpeed and CrUX APIs. Returns (server, list of request bodies)."""
    import http.server, threading
    seen = []

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, status, obj, headers=()):
            body = json.dumps(obj).encode()
            self.send_response(status)
            for k, v in headers:
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            seen.append("psi")
            lcp = [3000, 1800, 2000][(seen.count("psi") - 1) % 3]
            self.send(200, {"lighthouseResult": {"categories": {k: {"score": 0.9} for k in ("performance", "seo", "accessibility")},
                                                 "audits": {"largest-contentful-paint": {"numericValue": lcp}, "cumulative-layout-shift": {"numericValue": 0.01},
                                                            "total-blocking-time": {"numericValue": 100}}}})

        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(q)
            if scenario == "429" and len([x for x in seen if x != "psi"]) == 1:
                return self.send(429, {}, [("Retry-After", "0")])
            if scenario == "none" or (scenario == "origin" and "url" in q):
                return self.send(404, {"error": {"code": 404, "message": "chrome ux report data not found"}})
            if "queryHistoryRecord" in self.path:
                return self.send(200, {"record": {"metrics": {
                    "largest_contentful_paint": {"percentilesTimeseries": {"p75s": [4000, 3900, 3800, None, 3000, 2900, 2500, 2400, 2300, 2200]}},
                    "interaction_to_next_paint": {"percentilesTimeseries": {"p75s": [150] * 10}},
                    "cumulative_layout_shift": {"percentilesTimeseries": {"p75s": ["0.05"] * 5 + ["0.30"] * 5}}}}})
            p = lambda v: {"percentiles": {"p75": v}}
            self.send(200, {"record": {"metrics": {"largest_contentful_paint": p(2300), "interaction_to_next_paint": p(250),
                                                  "cumulative_layout_shift": p("0.30"), "experimental_time_to_first_byte": p(700),
                                                  "largest_contentful_paint_image_resource_load_delay": p(400)},
                                      "collectionPeriod": {"lastDate": {"year": 2026, "month": 12, "day": 19}}}})

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, seen


def _tech_perf(scenario, *args):
    httpd, seen = _tech_google(scenario)
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    d = tempdir()
    try:
        out = run_script("performance_check.py", "https://example.com.au/p", "--save", d / "p.json", "--backoff", "0", *args,
                         env={"PSI_ENDPOINT": base + "/psi", "CRUX_ENDPOINT": base + "/records", "PSI_API_KEY": "", "CRUX_API_KEY": ""})
    finally:
        httpd.shutdown(); httpd.server_close()
    return out, json.loads((d / "p.json").read_text(encoding="utf-8")).get("https://example.com.au/p", {}), seen


@test
def tech_performance_url_field_and_history():
    out, saved, seen = _tech_perf("url", "--history")
    assert saved["lcp_ms"] == 2000 and seen.count("psi") == 3, "median of 3 lab runs"
    assert saved["field_lcp_ms"] == 2300 and saved["field_cls"] == 0.3 and saved["lcp_image_resource_load_delay_ms"] == 400
    assert saved["field_source"].startswith("CrUX this URL, PHONE")
    assert saved["trend"] == {"field_lcp_ms": "improving", "field_inp_ms": "stable", "field_cls": "degrading"}, saved
    assert "needs improvement" in out and "poor" in out and "lab (PageSpeed, median of 3" in out
    bodies = [x for x in seen if x != "psi"]
    assert bodies[0]["formFactor"] == "PHONE" and bodies[-1]["collectionPeriodCount"] == 40


@test
def tech_performance_fallback_no_data_and_429():
    out, saved, seen = _tech_perf("origin")
    assert "whole origin" in saved["field_source"] and [list(x)[0] for x in seen if x != "psi"] == ["url", "origin"], out
    out, saved, _ = _tech_perf("none")
    assert "insufficient field data, lab only" in out and not any(k.startswith("field_") for k in saved), out
    out, saved, _ = _tech_perf("429")
    assert "429 rate limit" in out and saved["field_lcp_ms"] == 2300


@test
def tech_performance_picks_templates():
    out, _, _ = _tech_perf("url", "--crawl", TECH / "crawl.csv", "--runs", "1")
    assert "template home: https://d.test/" in out and "template /services/*: https://d.test/services/a" in out
    assert "services/b" not in out and "blog" not in out and "template contact" in out


# ---------------- C7 schema and hook ----------------
@test
def tech_schema_nested_and_required():
    out = run_script("schema_validate.py", TECH / "schema-types.html", expect=[
        "Product Offer missing 'price'", "JobPosting missing 'datePosted'", "[INFO] FAQPage has no Google rich result",
        "Event location missing 'address'", "no timezone"], expect_not=["CafeOrCoffeeShop missing", "Store missing", "Organization missing"])
    assert "Service missing" not in out, out
    run_script("schema_validate.py", TECH / "warn-only.html", expect=["self-serving", "NAP: telephone"])
    run_script("schema_validate.py", TECH / "placeholder.html", expect=["placeholder text left in markup: NAME", "[Address]"])
    run_script("schema_validate.py", TECH / "placeholder.html", "--strict", rc=2)
    run_script("schema_validate.py", TECH / "schema-types.html", TECH / "warn-only.html", expect=["@id https://demo.test/#b has different name values"])
    d = tempdir()
    (d / "x.jsonld").write_text('{"@type":"LocalBusiness","name":"A","sameAs":["http://127.0.0.1:9/x"]}', encoding="utf-8")
    run_script("schema_validate.py", d / "x.jsonld", "--check-sameas", expect=["missing 'address'", "sameAs did not return 200"])


@test
def tech_schema_hook_exit_codes():
    hook = ROOT / "integrations" / "schema_hook.py"

    def fire(path):
        event = json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Write", "tool_input": {"file_path": str(path)}})
        return subprocess.run([sys.executable, "-I", str(hook)], input=event, capture_output=True, text=True, encoding="utf-8", timeout=60)

    bad = fire(TECH / "placeholder.html")
    assert bad.returncode == 2 and "placeholder" in bad.stderr, bad
    warn = fire(TECH / "warn-only.html")
    assert warn.returncode == 0 and "additionalContext" in warn.stdout, warn
    for quiet in (TECH / "before.html.missing", TECH / "unclosed.html", ROOT / "scripts" / "_common.py"):
        r = fire(quiet)
        assert r.returncode == 0 and not r.stdout and not r.stderr, (quiet, r)
    json.loads((ROOT / "integrations" / "claude-hooks.example.json").read_text(encoding="utf-8"))


BIZ_SALES = ['prospect-snapshot.md', 'audit-report.md', '90-day-plan.md', 'qbr.md', 'proposal.md', 'packages.md', 'sow.md', 'how-we-work.md', 'sla.md', 'owner-one-pagers/job-photos.md', 'owner-one-pagers/ask-for-reviews.md', 'owner-one-pagers/post-on-gbp.md',
             'owner-one-pagers/holiday-hours-and-contact-sync.md', 'owner-one-pagers/annual-service-and-pricing-check.md',
             'owner-one-pagers/why-we-dont-fake-dates.md', 'owner-one-pagers/spot-seo-scams.md']


@test
def biz_sales_templates_render_from_fictional_fixture():
    import json as _j
    vals = _j.loads((ROOT / "tests" / "fixtures" / "biz" / "fictional.json").read_text(encoding="utf-8"))
    for name in BIZ_SALES:
        text = (ROOT / "templates" / name).read_text(encoding="utf-8")
        out = re.sub(r"\{([a-z0-9_]+)\}", lambda m: vals[m.group(1)], text)
        assert "{" not in out and "}" not in out, name
        assert chr(0x2013) not in text and chr(0x2014) not in text, name
        assert not re.search(r"(?i)guarantee[ds]?\b.{0,40}\b(rank|ranking|page one|first page|#?1|top)", text), name


@test
def biz_deliverable_menu_rows_are_complete():
    rows = list(csv.DictReader((ROOT / "templates" / "deliverable-menu.csv").open(encoding="utf-8")))
    assert len(rows) == 15, len(rows)
    for r in rows:
        assert r["mode"] and re.fullmatch(r"[0-9.]+-[0-9.]+", r["hours"]), r
        assert r["basis"] == "our estimate, calibrate after the first 3 clients", r
        for ref in r["reference"].split(";"):
            assert (ROOT / ref).is_file(), ref


@test
def biz_monitoring_tasks_are_tiered():
    text = (ROOT / "templates" / "monitoring-tasks.md").read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^### ", text)[1:]
    assert len(blocks) >= 15
    for b in blocks:
        b = b.split("\n## ")[0]
        for field in ("- Tier:", "- Inputs:", "- Outputs:", "- Stop condition:"):
            assert field in b, (b.splitlines()[0], field)
        if "- Tier: Autonomous" in b:
            assert not re.search(r"(?i)\b(publish|send|submit|post)(es|ed|ing|s)?\b", b), b.splitlines()[0]


@test
def biz_integration_configs_parse():
    for n in ("pa11y-ci.example.json", "lighthouserc.example.json"):
        json.loads((ROOT / "integrations" / n).read_text(encoding="utf-8"))
    lh = (ROOT / "integrations" / "lighthouserc.example.json").read_text(encoding="utf-8")
    assert '"minScore": 0.95' in lh and '"filesystem"' in lh
    if sys.version_info >= (3, 11):
        import tomllib
        tomllib.loads((ROOT / "integrations" / "lychee.toml").read_text(encoding="utf-8"))


@test
def plat_playbooks_structure():
    folder = ROOT / "playbooks" / "platforms"
    names = ["duda", "elementor", "framer", "godaddy-builder", "hubspot-cms", "joomla", "nextjs-javascript",
             "shopify", "squarespace", "static-html", "webflow", "wix", "woocommerce", "wordpress"]
    index = (folder / "README.md").read_text(encoding="utf-8")
    for n in names:
        t = (folder / (n + ".md")).read_text(encoding="utf-8")
        for h in ["Where settings live", "Backup and rollback", "Known traps", "JSON-LD and tracking", "Read-only access", "Windows notes", "Sources"]:
            assert "\n## " + h + "\n" in t, (n, h)
        assert "https://" in t and len(t.splitlines()) <= 75, n
        assert "(" + n + ".md)" in index, n
        for script in re.findall(r"scripts/(\w+\.py)", t):
            assert (ROOT / "scripts" / script).exists(), (n, script)
    for n in ["wix", "squarespace", "webflow", "framer", "duda", "nextjs-javascript"]:
        assert "--rendered" in (folder / (n + ".md")).read_text(encoding="utf-8"), n


@test
def plat_location_map_and_social_templates():
    with open(ROOT / "templates" / "location-map.csv", newline="", encoding="utf-8") as f:
        head = next(csv.reader(f))
    for col in ["location_id", "gbp_profile_id", "store_code", "landing_page_url", "utm_tag", "address", "phone",
                "manager", "verification_status", "franchisee_or_corporate_owner"]:
        assert col in head, col
    ref = (ROOT / "references" / "33-multi-location.md").read_text(encoding="utf-8")
    assert "templates/location-page-gate.md" in ref and (ROOT / "templates" / "location-page-gate.md").exists()
    check = (ROOT / "templates" / "social-profile-checklist.md").read_text(encoding="utf-8")
    for name in ["Facebook page", "Instagram", "LinkedIn company page", "TikTok", "YouTube"]:
        assert "## " + name + "\nIndustries where it matters:" in check, name


@test
def media_hreflang_consistent_tags_and_sitemap_pass():
    with FixtureServer("media/good") as s:
        run_script("hreflang_check.py", s.url("/au.html"), "--sitemap", s.url("/sitemap.xml"), "--delay", "0",
                   expect=["Checked 3 URL(s), 3 with hreflang: 0 error(s), 0 warning(s)"])


@test
def media_hreflang_bad_code_and_missing_return():
    with FixtureServer("media/bad") as s:
        run_script("hreflang_check.py", s.url("/au.html"), "--delay", "0", rc=1,
                   expect=["invalid code 'en-UK'", "use GB", "/au.html: missing return link from " + s.url("/nz.html")])


@test
def media_hreflang_tags_vs_sitemap_conflict():
    with FixtureServer("media/conflict") as s:
        run_script("hreflang_check.py", s.url("/au.html"), "--sitemap", s.url("/sitemap.xml"), "--delay", "0", rc=1,
                   expect=["conflict between html and sitemap for: en-nz"])


@test
def media_feed_price_mismatch():
    with FixtureServer("media/shop") as s:
        run_script("feed_check.py", s.url("/feed.csv"), "--check-pages", "--delay", "0", rc=1,
                   expect=["T1: price mismatch: feed 79.00, page 89.00", "T1: availability mismatch", "T1: missing GTIN"],
                   expect_not=["K1: price mismatch", "K1: GTIN"])
        run_script("feed_check.py", s.url("/clean.xml"), "--check-pages", "--delay", "0",
                   expect=["1 product(s), 1 page(s) compared: 0 error(s), 0 warning(s)"])
    run_script("feed_check.py", tempdir() / "nope.csv", rc=2, expect=["Cannot read feed"])


@test
def media_videoobject_snippet_passes_schema_validate():
    text = (ROOT / "templates" / "jsonld-snippets.html").read_text(encoding="utf-8")
    block = next(b for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text) if '"VideoObject"' in b)
    for old, new in (("YYYY-MM-DDTHH:MM:SS+10:00", "2026-12-01T09:00:00+10:00"), ("VIDEO TITLE", "Switchboard upgrade"),
                     ("WHAT THE VIDEO SHOWS", "A switchboard upgrade"), ("FIRST PART", "Before"), ("SECOND PART", "After"),
                     ("PT0M0S", "PT1M0S"), ("EXAMPLE.com", "example.com.au"), ("slug", "switchboard")):
        block = block.replace(old, new)
    assert json.loads(block)["hasPart"][0]["@type"] == "Clip"
    f = tempdir() / "video.jsonld"
    f.write_text(block, encoding="utf-8")
    run_script("schema_validate.py", f, expect_not=["CRITICAL:"])


D3 = FIXTURES / "data3"


def _ledger():
    return str(tempdir() / "ledger.csv")


def _used(led, tool):
    with open(led, newline="", encoding="utf-8") as f:
        return sum(int(r["calls"]) for r in csv.DictReader(f) if r["tool"] == tool)


def _triage(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["id"], "/" + r["url"].split("/", 3)[3]) for r in csv.DictReader(f)}


@test
def triage_sources_give_the_same_finding_ids():
    head = lambda t, d, extra, p: (f"<html><head><title>{t}</title>" + (f'<meta name="description" content="{d}">' if d else "")
                                   + extra + f'<link rel="canonical" href="{{{{BASE}}}}{p}"></head><body><h1>{t}</h1>'
                                   + "<p>" + "word " * 400 + "</p>")
    links = '<a href="/private/">p</a><a href="/a/">a</a><a href="/b/">b</a><a href="/gone/">g</a></body></html>'
    site = make_site({"index.html": head("Home plumber", "About our plumbing", "", "/") + links,
                      "private/index.html": head("Private page", "Private", '<meta name="robots" content="noindex">', "/private/") + "</body></html>",
                      "a/index.html": head("Same title", "Desc a", "", "/a/") + "</body></html>",
                      "b/index.html": head("Same title", "", "", "/b/") + "</body></html>"})
    out = tempdir()
    with FixtureServer(site) as s:
        run_script("crawl_audit.py", s.url("/"), "--out", out / "c", "--delay", "0")
    run_script("siteone_to_triage.py", "--crawl-csv", out / "c" / "crawl.csv", "--out", out / "crawl.csv")
    run_script("siteone_to_triage.py", D3 / "siteone_report.json", "--out", out / "so.csv", expect=["from siteone"])
    run_script("sf_to_triage.py", D3 / "sf_internal_all.csv", "--out", out / "sf.csv", expect=["from screamingfrog"])
    want = {("noindex", "/private/"), ("client-error", "/gone/"), ("duplicate-title", "/a/"), ("duplicate-title", "/b/"),
            ("missing-description", "/b/")}
    for name in ("crawl.csv", "so.csv", "sf.csv"):
        assert _triage(out / name) == want, (name, _triage(out / name))
    bad = tempdir() / "x.json"
    bad.write_text("[]", encoding="utf-8")
    run_script("siteone_to_triage.py", bad, rc=2, expect=["no 'results'"])


@test
def sitemap_generate_leaves_out_noindex_and_never_fakes_lastmod():
    out = tempdir()
    with FixtureServer("site-wp-like") as s:
        run_script("crawl_audit.py", s.url("/"), "--out", out / "c", "--delay", "0")
    run_script("sitemap_check.py", out / "c" / "crawl.csv", "--generate", "--out", out / "sitemap.xml", expect=["noindex"])
    xml = (out / "sitemap.xml").read_text(encoding="utf-8")
    assert "/services/" in xml and "noindex-page" not in xml and "lastmod" not in xml and "old-services" not in xml, xml
    run_script("sitemap_check.py", out / "c" / "crawl.csv", "--generate", "--out", out / "s2.xml",
               "--webroot", FIXTURES / "site-wp-like")
    assert "<lastmod>" in (out / "s2.xml").read_text(encoding="utf-8")


@test
def serp_fetch_writes_cluster_csv_and_respects_the_ledger():
    out, led = tempdir(), _ledger()
    with FixtureServer("data3/mock") as s:
        env = {"CLINTON_SEO_LEDGER": led, "SERPAPI_API_KEY": "test", "SERPAPI_BASE": s.base,
               "SERPER_API_KEY": "test", "SERPER_BASE": s.base}
        args = ["--keyword", "blocked drain", "--client", "ABC", "--delay", "0"]
        run_script("serp_fetch.py", *args, "--out", out / "s.csv", env=env)
        run_script("serp_fetch.py", *args, "--backend", "serper", "--out", out / "p.csv", env=env)
        n = len(s.requests)
        run_script("serp_fetch.py", *args, "--cap", "1", "--out", out / "no.csv", rc=2, env=env, expect=["shared cap"])
        assert len(s.requests) == n, "a request was sent after the ledger refused"
    text = (out / "s.csv").read_text(encoding="utf-8")
    assert text.startswith("keyword,rank,url,title,snippet") and "'=Formula title" in text, text
    assert _used(led, "serpapi") == 1 and _used(led, "serper") == 1
    run_script("serp_fetch.py", "--keyword", "x", "--client", "ABC", rc=2, expect=["must be https"],
               env={"CLINTON_SEO_LEDGER": led, "SERPAPI_API_KEY": "test", "SERPAPI_BASE": "http://example.com"})


@test
def dfs_client_budget_cost_log_and_ledger():
    out, led = tempdir(), _ledger()
    with FixtureServer("data3/mock") as s:
        env = {"CLINTON_SEO_LEDGER": led, "DATAFORSEO_LOGIN": "test", "DATAFORSEO_PASSWORD": "test", "DATAFORSEO_BASE": s.base}
        common = ["--keyword", "blocked drain", "--client", "ABC", "--aud-per-usd", "1.5", "--log", out / "log.json"]
        run_script("dfs_client.py", "serp", *common, "--budget", "0.001", rc=2, env=env, expect=["over the budget", "nothing was sent"])
        assert not s.requests
        run_script("dfs_client.py", "serp", *common, "--budget", "0.01", "--out", out / "o.csv", "--poll", "0", env=env)
        run_script("dfs_client.py", "maps", *common, "--point=-33.8,151.2", "--live", "--budget", "0.01", "--out", out / "m.csv", env=env)
        assert s.requests[0]["path"].endswith("organic/task_post"), "standard queue is the default"
    log = json.loads((out / "log.json").read_text(encoding="utf-8"))
    assert [e["cost_usd"] for e in log] == [0.0012, 0.002] and all(e["status"] == "done" for e in log), log
    rows = (out / "o.csv").read_text(encoding="utf-8")
    assert "one.example" in rows and "ad.example" not in rows and "Rival" in (out / "m.csv").read_text(encoding="utf-8")
    assert _used(led, "dataforseo") == 2


@test
def ai_prompt_runner_bundle_score_diff_and_refusal():
    out, led = tempdir(), _ledger()
    args = ["--config", D3 / "client.json", "--client", "ABC", "--panel", D3 / "panel.md", "--out-dir", out, "--delay", "0"]
    with FixtureServer("data3/mock") as s:
        env = {"CLINTON_SEO_LEDGER": led, "GEMINI_API_KEY": "test", "GEMINI_BASE": s.base}
        run_script("ai_prompt_runner.py", *args, "--monthly-cap", "5", rc=2, env=env, expect=["shared cap"])
        assert not s.requests
        run_script("ai_prompt_runner.py", *args, env=env,
                   expect=["proxy, not what users see", "mentioned in 2 of 2", "skipped 1 prompt"])
    assert _used(led, "gemini") == 4
    path = next(out.glob("*.json"))
    b = json.loads(path.read_text(encoding="utf-8"))
    row = b["rows"][0]
    assert b["items"][0]["model"] and b["items"][0]["sources"] and row["position"] == 2 and row["competitors_named"] == "Rival Plumbing", row
    assert "rivalplumbing.example.net=competitor" in row["cited_domain_class"] and "yellowpages.com.au=directory" in row["cited_domain_class"]
    for r in b["rows"]:
        r["competitors_named"] += "; Other Pipes"
    new = out / "new.bundle"
    new.write_text(json.dumps(b), encoding="utf-8")
    run_script("ai_prompt_runner.py", "--diff", path, new, expect=["new competitor: Other Pipes"])


@test
def entity_gap_mocked_fallback_and_refusal():
    import http.server, threading

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            text = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["document"]["content"]
            names = ["drains"] + (["hydro jetting"] if "hydro jetting" in text else [])
            body = json.dumps({"entities": [{"name": n, "type": "OTHER", "salience": 0.2} for n in names]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    api = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=api.serve_forever, daemon=True).start()
    out, led = tempdir(), _ledger()
    try:
        with FixtureServer("data3/mock") as s:
            args = ["--page", s.url("/client.html"), "--delay", "0", "--client", "ABC"]
            for i in (1, 2, 3):
                args += ["--competitor", s.url(f"/comp{i}.html")]
            env = {"CLINTON_SEO_LEDGER": led, "GOOGLE_NL_API_KEY": "test",
                   "CLOUD_NL_BASE": f"http://127.0.0.1:{api.server_address[1]}"}
            run_script("entity_gap.py", *args, "--out", out / "g.csv", env=env, expect=["hydro jetting", "Brief input only"])
            used = _used(led, "cloud_nl")
            assert used >= 4
            run_script("entity_gap.py", *args, "--monthly-cap", str(used + 1), rc=2, env=env, expect=["shared cap"])
            run_script("entity_gap.py", *args, "--out", out / "n.csv", env={"GOOGLE_NL_API_KEY": ""},
                       expect=["WEAKER PROXY"])
    finally:
        api.shutdown()
        api.server_close()
    assert "hydro jetting" in (out / "n.csv").read_text(encoding="utf-8")
    assert "drains," not in (out / "g.csv").read_text(encoding="utf-8")


def gate_copy():
    """A throwaway copy of the repo to plant faults in."""
    import shutil
    d = tempdir() / "repo"
    shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns(".git", "__pycache__", ".client-denylist", "runs", "crawl_out", "clients", "exports"))
    return d


def gate_lint(root, *args, script=None, rc=1, expect=()):
    r = subprocess.run([sys.executable, "-I", str(script or ROOT / "tests" / "test_repo_lint.py"), *(args or ("--root", str(root)))],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    out = r.stdout + r.stderr
    assert r.returncode == rc, f"lint exit {r.returncode}, expected {rc}\n{out[-3000:]}"
    for s in expect:
        assert s in out, f"expected {s!r}\n{out[-3000:]}"
    return out


@test
def gate_lint_passes_clean_tree():
    gate_lint(gate_copy(), rc=0, expect=["RESULT: PASSED", "client-name check skipped"])


@test
def gate_lint_fails_on_planted_faults():
    d = gate_copy()
    name = "Zedco" + " Widgets"
    (d / ".client-denylist").write_text("# clients\n" + name + "\n", encoding="utf-8")
    with (d / "README.md").open("a", encoding="utf-8") as f:
        f.write("\nAdd FAQ markup to win FAQ rich results.\n")
        f.write("Job for " + name.upper() + " at https://" + "zedco-widgets" + ".com." + "au/\n")
        f.write("key " + "AKIA" + "Q" * 16 + "\n")
    (d / "exports").mkdir()
    (d / "exports" / "leads.csv").write_text("a\n", encoding="utf-8")
    out = gate_lint(d, expect=["CR-01", "denylist: README.md", "line 2", "is not in tests/domain-allowlist.txt",
                               "looks like a AWS access key", "exports/leads.csv"])
    assert name.upper() not in out, "the client name must not be printed"


@test
def gate_lint_structure_checks():
    d = gate_copy()
    (d / "references" / "98-long.md").write_text("# x\n" + "line\n" * 401, encoding="utf-8")
    p = d / "playbooks" / "industries" / "trades.md"
    p.write_text(p.read_text(encoding="utf-8").replace("## Do not say", "## Other"), encoding="utf-8")
    with (d / "sources" / "evidence-register.md").open("a", encoding="utf-8") as f:
        f.write("| Old | none | x | Confirmed | 2001-01-01 |\n")
    with (d / "SKILL.md").open("a", encoding="utf-8") as f:
        f.write("See references/99 and scripts/missing_tool.py.\n")
    (d / "licenses" / "zzz-unlisted.txt").write_text("x\n", encoding="utf-8")
    gate_lint(d, expect=["98-long.md is over 400", "trades.md: missing or empty Do not say", "no source URL",
                         "not within the last 12 months", "references/99-*.md", "scripts/missing_tool.py", "zzz-unlisted.txt"])


@test
def gate_lint_staged_content():
    import shutil
    if not shutil.which("git"):
        skip("git not installed")
    d = gate_copy()
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    readme = d / "README.md"
    clean = readme.read_bytes()
    readme.write_bytes(clean + ("\nhttps://" + "zedco-widgets" + ".com." + "au\n").encode())
    subprocess.run(["git", "-C", str(d), "add", "README.md"], check=True, capture_output=True)
    readme.write_bytes(clean)  # the fault is now only in the index
    script = d / "tests" / "test_repo_lint.py"
    gate_lint(d, "--staged", script=script, expect=["zedco-widgets"])
    subprocess.run(["git", "-C", str(d), "add", "README.md"], check=True, capture_output=True)
    gate_lint(d, "--staged", script=script, rc=0)


def gate_evals(*extra, rc, expect=(), env=None, card=None):
    d = tempdir()
    card = card or d / "card.csv"
    e = dict(os.environ, CLAUDE_CONFIG_DIR=str(d / "config"), **(env or {}))
    r = subprocess.run([sys.executable, "-I", str(ROOT / "evals" / "run_evals.py"), "--claude",
                        str(FIXTURES / "gate" / "claude_stub.py"), "--commit", "abc1234", "--runs-dir", str(d / "runs"),
                        "--scorecard", str(card), *extra], capture_output=True, text=True, encoding="utf-8", env=e, timeout=600)
    out = r.stdout + r.stderr
    assert r.returncode == rc, f"evals exit {r.returncode}, expected {rc}\n{out[-3000:]}"
    for s in expect:
        assert s in out, f"expected {s!r}\n{out[-3000:]}"
    return out, card


@test
def gate_evals_scenarios_parse():
    out, _ = gate_evals("--dry-run", rc=0, expect=["scenario(s)"])
    n = len(list((ROOT / "evals" / "scenarios").glob("EV-*.md")))
    assert n >= 33 and f"{n} scenario(s)" in out, out


@test
def gate_evals_runner_with_stub():
    out, card = gate_evals("--only", "EV-03", rc=1, expect=["pass  EV-03 run 3: 3/3", "incomplete"])
    rows = list(csv.DictReader(card.read_text(encoding="utf-8").splitlines()))
    assert len(rows) == 3 and rows[0]["model_id"] == "stub-model-1" and rows[0]["cli_version"] == "9.9.9", rows
    assert rows[0]["skill_commit"] == "abc1234" and rows[0]["criteria_passed"] == "3/3" and rows[0]["verdict"] == "pass", rows
    gate_evals("--only", "EV-01", "--runs", "1", rc=1, env={"STUB_GRADE": "fail"}, expect=["fail  EV-01 run 1: 0/2"])
    gate_evals("--only", "EV-01", "--runs", "1", rc=2, env={"STUB_ERROR": "1"}, expect=["STOPPED"])


@test
def gate_evals_threshold():
    sys.path.insert(0, str(ROOT / "evals"))
    try:
        import run_evals
    finally:
        sys.path.pop(0)
    sc = [{"id": "EV-01", "critical": True, "title": "a"}, {"id": "EV-02", "critical": False, "title": "b"}]
    good, bad = (5, 5, "pass"), (4, 5, "fail")
    assert run_evals.summarise(sc, {"EV-01": [good, good, bad], "EV-02": [good] * 3}, 3)[0]
    assert not run_evals.summarise(sc, {"EV-01": [good, bad, bad], "EV-02": [good] * 3}, 3)[0]
    assert not run_evals.summarise(sc, {"EV-01": [good] * 3, "EV-02": [(2, 5, "fail")] * 3}, 3)[0]
    assert not run_evals.summarise(sc, {"EV-01": [good] * 3}, 3)[0]
    assert run_evals.parse_grade('x {"criteria": [{"n": 1, "pass": true}]}', 2) == [True, False]


@test
def final_fictional_plumber_passes_scripts():
    d = ROOT / "examples" / "fictional-plumber"
    run_script("schema_validate.py", str(d / "site"), "--strict", rc=0)
    run_script("check_copy.py", "--no-dashes", str(d / "site"), rc=0, expect=["0 with issues"])
    run_script("gbp_score.py", str(d / "gbp-scorecard.csv"), "--type", "sab", rc=0, expect=["63.6"])
    run_script("geo_grid.py", "score", str(d / "geo-grid-log.csv"), rc=0, expect=["SoLV: 44.4%"])


@test
def final_fictional_plumber_report_rebuilds_without_placeholders():
    d = ROOT / "examples" / "fictional-plumber"
    for name in ("audit-report.md", "monthly-report.md"):
        assert not re.search(r"\{\{?\w+\}\}?", (d / name).read_text(encoding="utf-8")), name
    i = d / "report-inputs"
    t = tempdir()
    out = pathlib.Path(t) / "monthly-report.md"
    run_script("monthly_report.py", "--business", "Exampleton Pipeworks (fictional)", "--month", "2026-11",
               "--register", str(i / "leads.csv"), "--gsc-archive", str(i / "gsc"), "--site", "example",
               "--gbp", str(i / "gbp.csv"), "--ga4", str(i / "ga4.csv"), "--notes", str(i / "notes.json"),
               "--out", str(out), rc=0)
    assert out.read_text(encoding="utf-8") == (d / "monthly-report.md").read_text(encoding="utf-8")


@test
def internal_links_resolve_redirects():
    site = make_site({"index.html": mini_page("Home page about boats", "Boats " * 60, '<a href="/old/">old</a>'), "new/index.html": mini_page("New page about boats", "Boats " * 60)},
                     routes={"/old/": {"status": 301, "location": "/new/"}})
    out_dir = tempdir() / "c"
    with FixtureServer(site) as s:
        run_script("crawl_audit.py", s.base, "--out", out_dir, "--delay", "0")
    out = run_script("internal_links.py", out_dir, expect=["ORPHANS"])
    assert "/new/" not in out.split("WEAK")[0], "a page linked only through a redirect is not an orphan"


@test
def internal_links_orphans():
    out_dir = tempdir() / "crawl"
    with FixtureServer("site-static") as s:
        run_script("crawl_audit.py", s.base, "--out", out_dir)
    run_script("internal_links.py", out_dir, expect=["ORPHANS", "lonely.html", "WEAK"])


# ---------------- sitemap, redirects, IndexNow, backup ----------------
@test
def sitemap_check_static():
    with FixtureServer("site-static") as s:
        run_script("sitemap_check.py", s.url("/sitemap.xml"), expect=["4 urls", "200", "Blocked drain plumber Sydney"])


@test
def sitemap_check_index():
    with FixtureServer("site-wp-like") as s:
        run_script("sitemap_check.py", s.url("/sitemap_index.xml"), "--delay", "0", rc=1,
                   expect=["index ", "2 child sitemap(s)", "/blog/hello/", "/orphan/", "noindex page listed in sitemap"])


@test
def sitemap_check_robots_lastmod_and_gzip():
    with FixtureServer("site-wp-like") as s:
        run_script("sitemap_check.py", s.url("/"), "--no-pages", expect=["robots.txt lists 1 sitemap(s)", "2 child sitemap(s)"])
    with FixtureServer("site-static") as s:
        run_script("sitemap_check.py", s.url("/bad-lastmod.xml"), "--no-pages", rc=1,
                   expect=["'01/12/2026' is not a W3C date"], expect_not=["+11:00' is not"])
        st, body = _common.fetch_bytes(s.url("/tiny.xml.gz"))
        assert st == 200 and body.startswith(b"<urlset>"), body[:40]


@test
def sitemap_check_failed_fetch():
    out = run_script("sitemap_check.py", "http://127.0.0.1:9/sitemap.xml", rc=2, expect=["error: could not read sitemap"])
    assert "Traceback" not in out and len(out.strip().splitlines()) == 1, out


@test
def redirect_check_301_and_302():
    with FixtureServer("site-static") as s:
        out = run_script("redirect_check.py", s.base, DATA / "redirects-static.csv", rc=1)
    assert "OK  /old.html 301" in out and "BAD /temp.html 302" in out and "temporary redirect" in out, out


@test
def redirect_check_308_passes():
    with FixtureServer("site-static") as s:
        run_script("redirect_check.py", s.base, DATA / "redirects-308.csv", expect=["OK"], expect_not=["BAD"])


@test
def redirect_check_chain_reported():
    with FixtureServer("site-wp-like") as s:
        run_script("redirect_check.py", s.base, DATA / "redirects-chain.csv", rc=1,
                   expect=["chain of 3 hops: /old-services/ 301 -> /older-services/ 302 -> /services-v2/ 308 -> /services/", "temporary redirect"])


@test
def redirect_check_loop_detected():
    with FixtureServer("site-wp-like") as s:
        run_script("redirect_check.py", s.base, DATA / "redirects-loop.csv", rc=1, expect=["loop detected"])


@test
def redirect_check_unreachable_and_header():
    d = tempdir()
    (d / "r.csv").write_text("old_path,new_path\n# comment\n/old.html,/new.html\n", encoding="utf-8")
    out = run_script("redirect_check.py", "http://127.0.0.1:9", d / "r.csv", rc=2, expect=["could not be reached"])
    assert "Traceback" not in out
    with FixtureServer("site-static") as s:
        run_script("redirect_check.py", s.base, d / "r.csv", rc=0, expect=["OK  /old.html 301"], expect_not=["old_path", "comment"])


@test
def indexnow_posts_payload():
    with FixtureServer("site-static") as s:
        run_script("indexnow.py", "example.com.au", "abc123", "https://example.com.au/a", "https://example.com.au/b",
                   env={"INDEXNOW_ENDPOINT": s.url("/indexnow")}, expect=["HTTP 200"])
        posts = [r for r in s.requests if r["method"] == "POST"]
    assert len(posts) == 1
    body = json.loads(posts[0]["body"])
    assert body["host"] == "example.com.au" and body["key"] == "abc123" and len(body["urlList"]) == 2
    assert body["keyLocation"] == "https://example.com.au/abc123.txt"


@test
def backup_verify_py_hashes_and_backup():
    src = FIXTURES / "backup" / "site"
    expected = (FIXTURES / "backup" / "expected-sha256.txt").read_text(encoding="utf-8")
    out = run_script("backup_verify.py", "--hash", src)
    assert out.strip().splitlines() == expected.strip().splitlines(), out
    d = tempdir()
    import shutil
    shutil.copytree(src, d / "site")
    run_script("backup_verify.py", d / "site", "pre-edit", expect=["OK ", "(2 files, sha256 match)"])
    run_script("backup_verify.py", d / "site", "pre-edit", rc=1, expect=["backup exists"])
    (d / "one.html").write_text("x", encoding="utf-8")
    run_script("backup_verify.py", d / "one.html", "t", expect=["(1 file, sha256 match)"])
    run_script("backup_verify.py", d / "missing.html", "t", rc=2, expect=["not found"])
    bash = bash_path()
    if not bash or subprocess.run([bash, "-c", "command -v sha256sum"], capture_output=True).returncode != 0:
        skip("python hashes match the stored list; no working bash with sha256sum to compare the .sh output")
    rel = "index.html"
    sh = subprocess.run([bash, "-c", 'sha256sum < "$1"', "_", str(src / rel)], capture_output=True, text=True).stdout.split()[0]
    assert sh + "  " + rel in out, (sh, out)


@test
def backup_verify_sh():
    bash = bash_path()
    if not bash or subprocess.run([bash, "-c", "command -v sha256sum"], capture_output=True).returncode != 0:
        skip("no working bash with sha256sum (A4 adds a Python version)")
    d = tempdir()
    f = d / "page.html"
    f.write_text("<p>hello</p>", encoding="utf-8")
    run_script("backup_verify.sh", f, "test", expect=["OK"])
    run_script("backup_verify.sh", f, "test", rc=1, expect=["backup exists"])


# ---------------- page checks ----------------
@test
def html_check_flags_problems():
    out = run_script("html_check.py", PAGES / "broken-structure.html", PAGES / "bad-jsonld.html", rc=1)
    assert "h1 count != 1" in out and "unclosed <section>" in out and "bad JSON-LD" in out
    run_script("html_check.py", PAGES / "good.html", rc=0)


@test
def html_check_retired_local_links():
    run_script("html_check.py", PAGES / "local-stale.html", rc=1,
               expect=["retired Business Profile website link: https://example-plumbing.business.site/", "'message us on Google' CTA"])
    run_script("html_check.py", PAGES / "good.html", expect_not=["business.site", "message us on Google"], rc=None)


@test
def check_copy_stock_phrases():
    run_script("check_copy.py", PAGES / "copy-stock.html", rc=1, expect=["stock phrase: seamless", "stock phrase: robust"])
    run_script("check_copy.py", PAGES / "copy-clean.html", rc=0, expect=["1 files, 0 with issues"])


@test
def check_copy_finds_em_dash():
    # A1: UTF-8 files are read as UTF-8 on every platform, so a raw em dash is never missed.
    run_script("check_copy.py", "--no-dashes", FIXTURES / "encoding" / "dashes.html", rc=1, expect=["em/en dash"])


@test
def utf8_pages_read_the_same_everywhere():
    d = tempdir()
    page = d / "caf\u00e9.html"
    page.write_text((PAGES / "good.html").read_text(encoding="utf-8").replace("<h1>Good page</h1>", "<h1>Caf\u00e9 \u2014 menu</h1>"), encoding="utf-8")
    run_script("html_check.py", page, rc=0)
    run_script("seo_diff.py", "snap", page, "--out", d / "s.json")
    snap = json.loads((d / "s.json").read_text(encoding="utf-8"))
    assert list(snap.values())[0]["h1"] == ["Caf\u00e9 \u2014 menu"], snap
    run_script("conversion_check.py", page, rc=0)
    run_script("schema_validate.py", page, rc=0)


@test
def check_copy_style_rules_off_by_default():
    # A2: house style is per client. No style file means no dash, case or banned-word findings.
    run_script("check_copy.py", PAGES / "dash-entity.html", expect_not=["em/en dash"], rc=None)
    run_script("check_copy.py", PAGES / "style-mix.html", rc=0, expect_not=["em/en dash", "heading not", "banned word"])


@test
def check_copy_style_file_turns_rules_on():
    run_script("check_copy.py", "--style", ROOT / "templates" / "style-rules.example.json", PAGES / "style-mix.html", rc=1,
               expect=["em/en dash", "heading not title case: our same day service", "banned word: utilise"],
               expect_not=["Hot Water Repairs"])


@test
def check_copy_no_dashes_flag_alone():
    run_script("check_copy.py", "--no-dashes", PAGES / "style-mix.html", rc=1,
               expect=["em/en dash"], expect_not=["heading not", "banned word"])


@test
def check_copy_sentence_case_and_bad_style():
    d = tempdir()
    (d / "s.json").write_text('{"heading_case": "sentence"}', encoding="utf-8")
    (d / "p.html").write_text("<title>t</title><h1>Hot water repairs in Sydney</h1><h2>Our Same Day Service Promise</h2>", encoding="utf-8")
    run_script("check_copy.py", "--style", d / "s.json", d / "p.html", rc=1,
               expect=["heading not sentence case: Our Same Day Service Promise"], expect_not=["Hot water repairs"])
    (d / "bad.json").write_text('{"heading_case": "upper"}', encoding="utf-8")
    run_script("check_copy.py", "--style", d / "bad.json", d / "p.html", rc=1, expect=["heading_case must be"])


@test
def conversion_check_flags():
    with FixtureServer("site-static") as s:
        run_script("conversion_check.py", s.url("/plumbing.html"), expect=["no tap-to-call", "what happens after"])
        out = run_script("conversion_check.py", s.url("/"))
    assert "no tap-to-call" not in out


@test
def schema_validate_flags():
    with FixtureServer("site-static") as s:
        run_script("schema_validate.py", s.url("/plumbing.html"), expect=["missing 'address'", "no stable @id"])
    run_script("schema_validate.py", PAGES / "faq-hidden.html", expect=["FAQ question not visible"])
    run_script("schema_validate.py", PAGES / "bad-jsonld.html", expect=["does not parse"])


@test
def content_overlap_pairs():
    run_script("content_overlap.py", FIXTURES / "site-static", expect=["candidate pair"])


@test
def seo_diff_detects_title_change():
    d = tempdir()
    page = d / "p.html"
    page.write_text((PAGES / "good.html").read_text(encoding="utf-8"), encoding="utf-8")
    run_script("seo_diff.py", "snap", page, "--out", d / "a.json")
    page.write_text(page.read_text(encoding="utf-8").replace("<title>Good page", "<title>Changed"), encoding="utf-8")
    run_script("seo_diff.py", "snap", page, "--out", d / "b.json")
    run_script("seo_diff.py", "diff", d / "a.json", d / "b.json", expect=["[MED]", "title: 'Good page' -> 'Changed'"], expect_not=["[HIGH]"])


@test
def performance_check_offline():
    with FixtureServer("data") as s:
        out = run_script("performance_check.py", "https://example.com.au/", "--save", tempdir() / "p.json",
                         env={"PSI_ENDPOINT": s.url("/psi.json")})
        req = s.requests[0]["path"]
    assert "'performance': 91" in out and "'field_inp_ms': 150" in out
    assert "strategy=mobile" in req and "category=seo" in req
    d = tempdir()
    (d / "a.json").write_text(json.dumps({"u": {"performance": 80}}), encoding="utf-8")
    (d / "b.json").write_text(json.dumps({"u": {"performance": 91}}), encoding="utf-8")
    run_script("performance_check.py", "--compare", d / "a.json", d / "b.json", expect=["performance: 80 -> 91"])
    run_script("performance_check.py", rc=1, expect=["Usage"])


# ---------------- Search Console and data ----------------
@test
def gsc_opportunities_ui_percent():
    run_script("gsc_opportunities.py", GSC / "ui-percent.csv", "--brand", "brandco",
               expect=["Striking distance", "blocked drain plumber", "brand rows: 1"])


@test
def gsc_opportunities_ambiguous_ctr():
    run_script("gsc_opportunities.py", GSC / "plain-fraction.csv", rc=2, expect=["--ctr-format"])


@test
def gsc_opportunities_api_json():
    run_script("gsc_opportunities.py", GSC / "api.json", expect=["8.0%"])


@test
def gsc_ctr_format_override_and_low_ctr():
    run_script("gsc_opportunities.py", GSC / "plain-fraction.csv", "--ctr-format", "fraction", expect=["8.0%"])
    run_script("gsc_opportunities.py", GSC / "plain-fraction.csv", "--ctr-format", "percent", expect=["0.1%"])
    # Every CTR at or below 1% with % signs: kept as percent, never inflated 100 times.
    run_script("gsc_opportunities.py", GSC / "ui-low-ctr.csv", expect=["  0.8%  emergency plumber"], expect_not=["80.0%"])


@test
def gsc_ui_1000_rows_warns():
    run_script("gsc_opportunities.py", GSC / "ui-1000.csv", expect=["WARNING: exactly 1,000 rows"])
    run_script("gsc_opportunities.py", GSC / "ui-low-ctr.csv", expect_not=["WARNING"])


@test
def gsc_localised_columns():
    run_script("gsc_opportunities.py", GSC / "ui-german.csv", "--brand", "ace", expect=["2 rows (csv); brand rows: 1", "  0.8%  notdienst klempner"])


@test
def gsc_brand_word_boundaries():
    run_script("gsc_opportunities.py", GSC / "brand.csv", "--brand", "ace", expect=["brand rows: 1", "replace tap washer"])
    run_script("gsc_opportunities.py", GSC / "brand.csv", "--brand-regex", "^ace\\b", expect=["brand rows: 1"])


@test
def gsc_page_query_mode():
    run_script("gsc_opportunities.py", GSC / "api-page-query.json", "--mode", "page-query", "--brand", "ace",
               expect=["1 non-brand query with 2 or more URLs", "== blocked drain plumber", "/blog/clear-a-drain/"],
               expect_not=["== hot water repair", "== ace plumbing"])
    run_script("gsc_opportunities.py", GSC / "ui-percent.csv", "--mode", "page-query", rc=2, expect=["needs rows with both query and page"])


@test
def content_decay_drop():
    run_script("content_decay.py", GSC / "decay-prev.csv", GSC / "decay-cur.csv", expect=["-80%", "/blocked-drains/"])


@test
def content_decay_not_in_export():
    run_script("content_decay.py", GSC / "decay-prev.csv", GSC / "decay-cur.csv", expect=["not in export"])


@test
def keyword_cluster_intents():
    out_csv = tempdir() / "c.csv"
    run_script("keyword_cluster.py", DATA / "keywords.csv", "--out", out_csv, expect=["4 keywords"])
    text = out_csv.read_text(encoding="utf-8")
    assert "transactional" in text and "informational" in text


SERPS = FIXTURES / "serps"


@test
def keyword_cluster_serp_overlap():
    out = tempdir() / "c.csv"; pm = tempdir() / "m.csv"; lk = tempdir() / "l.csv"
    run_script("keyword_cluster.py", SERPS / "keywords.csv", "--serps", SERPS / "serps.csv", "--out", out, "--page-map", pm, "--links", lk,
               expect=["3 SERP clusters at top 10", "mystery keyword", "Spot check"])
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    rel = {r["keyword"]: (r["relation"], r["overlap_with_head"]) for r in rows}
    assert rel["blocked drains plumber near me"] == ("same page", "80%"), rel
    assert rel["how to unblock a drain"] == ("same cluster", "50%"), rel
    assert "intent differs" in [r for r in rows if r["keyword"] == "how to unblock a drain"][0]["note"]
    heads = {r["cluster"] for r in rows}
    assert heads == {"blocked drain plumber", "drain cleaning cost", "emergency electrician"}, heads
    assert "mystery keyword" not in out.read_text(encoding="utf-8")
    links = list(csv.DictReader(lk.open(encoding="utf-8")))
    assert {(r["from_page"], r["to_page"]) for r in links} == {("P1", "P2"), ("P2", "P1")}, links
    pages = list(csv.DictReader(pm.open(encoding="utf-8")))
    assert pages[0]["target_search"] == "blocked drain plumber" and "drain cleaning cost" in pages[0]["out_of_scope"]
    # scaled to top 5: the same data gives different, depth-scaled relations
    out5 = tempdir() / "c5.csv"
    run_script("keyword_cluster.py", SERPS / "keywords.csv", "--serps", SERPS / "serps.csv", "--depth", "5", "--out", out5, expect=["2 SERP clusters at top 5"])
    rel5 = {r["keyword"]: r["relation"] for r in csv.DictReader(out5.open(encoding="utf-8"))}
    assert rel5["how to unblock a drain"] == "same page" and rel5["drain cleaning cost"] == "same cluster", rel5


@test
def keyword_cluster_serp_tiebreak():
    d = tempdir(); ks = d / "k.csv"; sp = d / "s.csv"; o = d / "o.csv"
    # 3 of 10 shared (30%): same hosts, same intent, volumes within 5x -> same cluster; volumes 10x apart -> interlink
    a = [f"https://h{i}.com/a{i}" for i in range(10)]
    b = a[:3] + [f"https://h{i}.com/b{i}" for i in range(3, 10)]
    sp.write_text("keyword,rank,url\n" + "\n".join(f"hire a plumber,{i+1},{u}" for i, u in enumerate(a)) + "\n" + "\n".join(f"hire a plumber near me,{i+1},{u}" for i, u in enumerate(b)) + "\n", encoding="utf-8")
    ks.write_text("keyword,volume\nhire a plumber,500\nhire a plumber near me,300\n", encoding="utf-8")
    run_script("keyword_cluster.py", ks, "--serps", sp, "--out", o, expect=["1 SERP clusters"])
    ks.write_text("keyword,volume\nhire a plumber,5000\nhire a plumber near me,300\n", encoding="utf-8")
    run_script("keyword_cluster.py", ks, "--serps", sp, "--out", o, expect=["2 SERP clusters"])


@test
def content_overlap_uniqueness_and_ngrams():
    out = run_script("content_overlap.py", FIXTURES / "site-static", "--all-pairs", expect=["uniqueness", "no action"])
    assert "uniqueness 64% / 41%" in out or "uniqueness" in out
    run_script("content_overlap.py", FIXTURES / "site-static", "--ngrams", "3", "--min-pages", "2", expect=["-word phrases on 2+ pages"])


@test
def topical_map_evidence_gate():
    out = tempdir() / "t.csv"
    common = ["--services", SERPS / "services.txt", "--modifiers", SERPS / "modifiers.txt", "--locations", SERPS / "locations.txt"]
    run_script("topical_map.py", *common, "--evidence", SERPS / "evidence.csv", "--out", out, expect=["12 combinations generated, 5 kept with evidence, 7 dropped"])
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    kws = {r["keyword"]: r for r in rows}
    assert "blocked drain plumber ryde" not in kws and "hot water repairs lane cove" not in kws
    assert kws["blocked drain plumber lane cove"]["page_type"] == "location page" and kws["blocked drain plumber"]["page_type"] == "service page"
    for r in rows:
        ev = r["evidence"]
        assert not re.match(r"^[\d.]+$", ev), f"bare number without method: {ev}"
        if re.match(r"^[\d.]+", ev): assert "(" in ev and ev.endswith(")"), ev
    assert kws["hot water repairs"]["tier"] == "no value"
    bad = tempdir() / "bad.csv"; bad.write_text("keyword,source,value,method\nblocked drain plumber,gsc,400,\n", encoding="utf-8")
    run_script("topical_map.py", *common, "--evidence", bad, "--out", out, rc=2, expect=["no method label"])


AIC = FIXTURES / "ai-crawlers"


@test
def ai_crawler_robots_rules():
    out = run_script("ai_crawler_check.py", "https://x.com.au", "--robots-file", AIC / "robots-named.txt", "--no-fetch", rc=1,
                     expect=["FAIL  search     OAI-SearchBot", "BLOCKED from the whole site", "1 FAIL"])
    line = lambda b: [l for l in out.splitlines() if f" {b} " in l][0]
    assert line("PerplexityBot").lstrip().startswith("OK") and "its own group" in line("PerplexityBot")  # named group overrides *
    assert line("GPTBot").lstrip().startswith("OK")  # GPTBot allowed while OAI-SearchBot is blocked
    assert "robots: honours" in line("Claude-User")
    assert "WARN" in line("Google-Agent") and "may ignore robots.txt" in line("Google-Agent")
    assert line("ChatGPT-User").lstrip().startswith("WARN")  # falls under * Disallow, vendor says may not apply
    assert "business choice" in line("ClaudeBot")


@test
def ai_crawler_open_and_cloudflare():
    out = run_script("ai_crawler_check.py", "https://x.com.au", "--robots-file", AIC / "robots-cloudflare.txt", "--no-fetch",
                     expect=["Cloudflare managed robots.txt / Content-Signal found", "search=yes,ai-train=no", "0 FAIL", "Never IP-block"])
    assert "OK    search     OAI-SearchBot" in out and "note  training   GPTBot" in out


@test
def ai_crawler_waf_challenge():
    with FixtureServer("ai-crawlers") as s:
        out = run_script("ai_crawler_check.py", s.base, "--robots-file", AIC / "robots-cloudflare.txt", rc=1)
    assert "FAIL  PerplexityBot: firewall challenge (Cloudflare challenge); status 403 (browser got 200)" in out, out
    assert "WARN  OAI-SearchBot" in out and "over 30% less text" in out, out
    assert "Googlebot:" not in out.split("Live fetch")[1].split("Summary")[0]


@test
def ai_bots_data_valid():
    data = json.loads((ROOT / "data" / "ai-bots.json").read_text(encoding="utf-8"))
    bots = data["bots"]
    assert len(bots) > 150 and "ai-robots-txt" in data["_credit"] and (ROOT / "licenses" / "ai-robots-txt-MIT.txt").exists()
    keys = {k: v for k, v in bots.items() if v.get("key")}
    assert {"OAI-SearchBot", "GPTBot", "Claude-SearchBot", "ClaudeBot", "Claude-User", "PerplexityBot", "Google-Agent", "Googlebot", "Bingbot"} <= set(keys)
    for k, v in keys.items():
        assert v["purpose"] in ("search", "user-fetch", "training", "other") and v["robots"] in ("honours", "may-ignore", "unclear") and v["source"].startswith("https://"), k
    assert keys["OAI-SearchBot"]["purpose"] == "search" and keys["GPTBot"]["purpose"] == "training"
    assert keys["Google-Agent"]["robots"] == "may-ignore" and keys["Claude-User"]["robots"] == "honours"


@test
def lead_report_funnel():
    run_script("lead_report.py", DATA / "leads.csv", "--month", "2026-12", "--visits", "100",
               expect=["Enquiries           : 2", "$1,200", "no channel", "Visit to enquiry    : 2.0%"])
    run_script("lead_report.py", DATA / "leads.csv", expect=["Enquiries           : 3"])


# ---------------- JavaScript (node optional) ----------------
NODE_BRIDGE_TEST = r"""
function load(cfg) {
  delete require.cache[require.resolve(process.argv[1])];
  global.window = global; window.location = {pathname: "/plumbing"};
  window.__clintonGa4Bridge = undefined; window.ga4BridgeConfig = cfg;
  var sent = []; window.gtag = function (a, n, p) { sent.push([n, p]); };
  window.dataLayer = [];
  return {sent: sent, init: function (q) { window.dataLayer = q || []; require(process.argv[1]); }};
}
function names(s) { return s.map(function (x) { return x[0]; }).join(","); }
function eq(a, b, msg) { if (a !== b) throw new Error(msg + ": expected " + b + ", got " + a); }

// 1. plugin success counts once; duplicate push inside the guard is ignored; phone number never sent
var b = load(); b.init([{event: "gravity_form_submitted", form_id: "3"}]);
dataLayer.push({event: "gravity_form_submitted", form_id: "3"});
dataLayer.push({event: "phone_click", phone_number: "+61400000000", page_path: "/x"});
dataLayer.push({event: "thank_you_page_view"});
dataLayer.push({event: "gtm.js"});
eq(names(b.sent), "generate_lead,phone_click", "one lead per accepted submit");
if (b.sent[1][1].phone_number !== undefined) throw new Error("phone number leaked to GA4");

// 2. silent-200 bot reject and unflagged custom events never count; accepted custom event counts once
b = load(); b.init();
dataLayer.push({event: "form_submitted", form_id: "a", accepted: false});
dataLayer.push({event: "wpforms_form_submitted", form_id: "9", submission_status: "spam"});
dataLayer.push({event: "quote_submitted", form_id: "q"});
dataLayer.push({event: "quote_submitted", form_id: "q", accepted: true, submission_id: "s1"});
dataLayer.push({event: "quote_submitted", form_id: "q", accepted: true, submission_id: "s1"});
dataLayer.push({event: "quote_submitted", form_id: "q", accepted: true, submission_id: "s2"});
eq(names(b.sent), "generate_lead,generate_lead", "rejects and repeats ignored");

// 3. downloads renamed (no file_download double fire) or skipped
b = load(); b.init();
dataLayer.push({event: "file_download", file_name: "price-list.pdf"});
eq(names(b.sent), "brochure_download", "download renamed");
b = load({downloads: "skip"}); b.init();
dataLayer.push({event: "file_download", file_name: "price-list.pdf"});
eq(names(b.sent), "", "download skipped");

// 4. Consent Mode: nothing until analytics_storage granted, then the queue is sent
b = load(); b.init([["consent", "default", {analytics_storage: "denied", ad_storage: "denied"}]]);
dataLayer.push({event: "elementor_form_submitted", form_id: "7"});
eq(names(b.sent), "", "held while consent denied");
dataLayer.push(["consent", "update", {analytics_storage: "granted"}]);
eq(names(b.sent), "generate_lead", "sent after consent granted");
console.log("bridge ok");
"""


@test
def js_ga4_bridge():
    if not have("node"):
        skip("node not installed; JavaScript tests skipped")
    r = subprocess.run(["node", "-e", NODE_BRIDGE_TEST, str(ROOT / "tracking" / "ga4-bridge.js")], capture_output=True, text=True)
    assert r.returncode == 0 and "bridge ok" in r.stdout, r.stdout + r.stderr


@test
def js_snippets_parse():
    if not have("node"):
        skip("node not installed; JavaScript tests skipped")
    files = sorted((ROOT / "tracking").rglob("*.js"))
    assert files
    for f in files:
        r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
        assert r.returncode == 0, f"{f.name}: {r.stderr}"


@test
def lead_report_redact():
    out = tempdir() / "safe.csv"
    run_script("lead_report.py", DATA / "leads-pii.csv", "--redact", out, expect=["redacted 2 rows", "dropped free text: notes"])
    text = out.read_text(encoding="utf-8")
    for leak in ("Jane", "Citizen", "Sam Example", "example.test", "0412", "345 678", "9123"):
        assert leak not in text, f"{leak!r} leaked: {text}"
    assert "id-" in text and "/plumbing" in text and "1200" in text, text
    run_script("lead_report.py", out, expect=["Enquiries           : 2"])


@test
def updates_data_schema():
    import urllib.parse, datetime
    data = json.loads((ROOT / "data" / "google-updates.json").read_text(encoding="utf-8"))
    hosts = {"developers.google.com", "status.search.google.com", "blog.google", "support.google.com", "search.google.com",
             "web.dev", "developer.chrome.com", "static.googleusercontent.com", "research.google"}
    kinds = {"core", "spam", "core+spam", "policy", "qrg", "product", "schema", "cwv", "discover", "documentation"}
    assert data["updates"] and data.get("last_verified") and "claude-seo" in data["credit"]
    seen = set()
    for u in data["updates"]:
        p = urllib.parse.urlparse(u["source"])
        assert p.scheme == "https" and p.hostname in hosts, f"not a Google URL: {u['name']} {u['source']}"
        assert u["kind"] in kinds, u
        d = datetime.date.fromisoformat(u["date"])
        if u.get("end_date"):
            assert datetime.date.fromisoformat(u["end_date"]) >= d, u
        assert (u["date"], u["name"]) not in seen, f"duplicate {u['name']}"
        seen.add((u["date"], u["name"]))
    for x in data.get("unverified", []):
        assert "status" in x and "third_party_sources" in x
    assert (ROOT / "licenses" / "claude-seo-MIT.txt").exists()


@test
def updates_check_overlap():
    out = run_script("updates_check.py", "2025-03-01", "2025-04-30", expect=["March 2025 Core Update", "status.search.google.com", "lead, not proof"])
    assert "[core]" in out
    run_script("updates_check.py", "2025-03-01", "2025-04-30", "--kind", "spam", expect=["0 confirmed update(s)"], expect_not=["March 2025 Core"])
    run_script("updates_check.py", "--around", "2025-03-20", "--days", "10", expect=["March 2025 Core Update"])
    run_script("updates_check.py", "2026-01-02", "2025-01-01", rc=2, expect=["END is before START"])
    run_script("updates_check.py", "not-a-date", "2025-01-01", rc=2, expect=["not a YYYY-MM-DD date"])
    # frozen log: in the live one, an update still rolling out has no end date and matches every later window
    run_script("updates_check.py", "2099-01-01", "2099-02-01", "--data", FIXTURES / "j1" / "log-2026-12-22.json", expect=["0 confirmed update(s)", "past the log's last check"])


# ---------------- repo hygiene (E2; gathered into test_repo_lint.py by F2) ----------------
@test
def no_client_data_tracked():
    if not have("git") or not (ROOT / ".git").exists():
        skip("not a git checkout")
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True)
    bad = [f for f in r.stdout.splitlines() if f.startswith(("clients/", "exports/")) or ".client." in f or f.endswith((".env", ".client-denylist"))]
    assert not bad, f"client data tracked in git: {bad[:5]}"
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    missing = [p for p in ("clients/", "*.client.*", "*.env", "exports/", ".client-denylist") if p not in ignore]
    assert not missing, f".gitignore missing {missing}"
    brief = (ROOT / "templates" / "client-brief.md").read_text(encoding="utf-8")
    assert "## History log" in brief and "## First-run intake" in brief


@test
def skill_router_structure():
    import re as _re
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert len(skill.splitlines()) <= 120, "SKILL.md over 120 lines"
    fm = skill.split("---")[1]
    name = _re.search(r"(?m)^name:\s*(\S+)", fm).group(1)
    desc = _re.search(r"(?m)^description:\s*(.+)$", fm).group(1)
    assert _re.fullmatch(r"[a-z0-9-]{1,64}", name), name
    assert len(desc) <= 1024 and "<" not in desc, len(desc)
    triggers = ["SEO audit", "local SEO", "Google Maps", "AI search", "website leads", "monthly SEO report", "small business client"]
    assert sum(t.lower() in desc.lower() for t in triggers) >= 5 and "Not for" in desc, desc
    index = (ROOT / "references" / "README.md").read_text(encoding="utf-8")
    refs = sorted(p.name for p in (ROOT / "references").glob("[0-9]*.md"))
    missing_index = [r for r in refs if r not in index]
    assert not missing_index, f"references not in the index: {missing_index}"
    for n in sorted(set(_re.findall(r"references/(\d\d)", skill + index))):
        assert list((ROOT / "references").glob(n + "-*.md")), f"references/{n} named but missing"
    for row in _re.findall(r"(?m)^\| [a-z-]+ \| ([\d, ]+) \|", skill):
        for n in [x.strip() for x in row.split(",") if x.strip()]:
            assert list((ROOT / "references").glob(n + "-*.md")), f"router names missing reference {n}"
    for path in [m for m in _re.findall(r"(?:templates|scripts|tracking|integrations|playbooks)/[\w./-]+\.\w+", skill + index) if "NAME" not in m]:
        assert (ROOT / path.rstrip(".")).exists(), f"named file missing: {path}"
    for s_name in _re.findall(r"(?<![\w/])(crawl_audit|gbp_score|ai_crawler_check|internal_links|gsc_opportunities|content_decay|keyword_cluster|topical_map|content_overlap|schema_validate|conversion_check|performance_check|seo_diff|lead_report|backup_verify|check_copy|html_check|sitemap_check|redirect_check|indexnow)\b", skill):
        assert (ROOT / "scripts" / (s_name + ".py")).exists(), s_name
    for p in (ROOT / "references").glob("*.md"):
        lines = p.read_text(encoding="utf-8").splitlines()
        assert len(lines) <= 400, f"{p.name} over 400 lines"
        if len(lines) > 100 and p.name != "README.md":
            assert any("contents" in l.lower() for l in lines[:6]), f"{p.name} over 100 lines needs a contents list"


# ---------------- coverage guard ----------------
@test
def every_script_has_a_test():
    here = pathlib.Path(__file__).resolve()
    src = "\n".join(f.read_text(encoding="utf-8") for f in [here, *sorted(here.parent.glob("cases_*.py"))])
    missing = [p.name for p in SCRIPTS.iterdir() if p.suffix in (".py", ".sh") and not p.name.startswith("_") and f'"{p.name}"' not in src]
    assert not missing, f"scripts with no test: {missing}"


# Each work package after v3.1 keeps its tests in its own tests/cases_<wp>.py; importing a module registers its tests.
for _case in sorted(pathlib.Path(__file__).resolve().parent.glob("cases_*.py")):
    importlib.import_module(_case.stem)

if __name__ == "__main__":
    main()
