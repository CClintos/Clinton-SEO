#!/usr/bin/env python3
"""Offline tests for every script. Run: python -I tests/test_scripts.py  (Windows)  or  python3 -I tests/test_scripts.py
Optional filter: python -I tests/test_scripts.py crawl   (runs tests whose name contains "crawl").
Known defects are marked xfail with the work package that owns the fix (see ROADMAP.md).
No test touches the internet: everything runs against tests/fixtures on 127.0.0.1."""
import csv, json, os, pathlib, re, subprocess, sys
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
    run_script("updates_check.py", "2099-01-01", "2099-02-01", expect=["0 confirmed update(s)", "past the log's last check"])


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
    src = pathlib.Path(__file__).read_text(encoding="utf-8")
    missing = [p.name for p in SCRIPTS.iterdir() if p.suffix in (".py", ".sh") and not p.name.startswith("_") and f'"{p.name}"' not in src]
    assert not missing, f"scripts with no test: {missing}"


if __name__ == "__main__":
    main()
