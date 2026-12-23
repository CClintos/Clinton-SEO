"""P1 to P3 (v3.5.1): ordinary redirects are crawled, an unread site is not a clean one, Excel dates still count."""
import csv, json, sys, types
from harness import SCRIPTS, FixtureServer, run_script, tempdir, test

NAMES = ("about", "services", "contact")
WORDS = "word " * 250


def _site(routes=None, robots="User-agent: *\nAllow: /\n"):
    """Links are written without the final slash; the server adds it with a 301, as most hosts do."""
    d = tempdir()
    links = "".join(f'<a href="/{n}">{n}</a>' for n in NAMES)
    r = {}
    for n in ("",) + NAMES:
        (d / n).mkdir(exist_ok=True)
        (d / n / "index.html").write_text(f"<html><head><title>{n or 'home'} page</title></head><body><h1>x</h1>{links}{WORDS}</body></html>", encoding="utf-8")
        if n:
            r["/" + n] = {"status": 301, "location": f"/{n}/"}
    (d / "robots.txt").write_text(robots, encoding="utf-8")
    r.update(routes or {})
    (d / "_routes.json").write_text(json.dumps(r), encoding="utf-8")
    return d


def _crawl(base, *args, **kw):
    out = tempdir() / "c"
    text = run_script("crawl_audit.py", base, "--out", out, "--delay", "0", *args, **kw)
    with open(out / "crawl.csv", encoding="utf-8", newline="") as f:
        return text, list(csv.DictReader(f))


@test
def p1_slash_redirects_are_crawled_not_called_loops():
    with FixtureServer(_site()) as s:
        text, rows = _crawl(s.base)
        fetched = [r["path"] for r in s.requests]
    assert "4 HTML pages 200 OK" in text and "loops: 0" in text, text
    assert sorted(r["url"].split("/", 3)[3] for r in rows if r["title"]) == ["", "about/", "contact/", "services/"], rows
    assert all(fetched.count(f"/{n}/") == 1 for n in NAMES), fetched


@test
def p1_real_loops_are_still_reported():
    loop = {"/about": {"status": 302, "location": "/a2"}, "/a2": {"status": 302, "location": "/about"},
            "/contact": {"status": 302, "location": "/contact"}}
    with FixtureServer(_site(loop)) as s:
        text, _ = _crawl(s.base)
    assert "loops: 2" in text and "2 HTML pages 200 OK" in text, text


@test
def p1_https_and_www_redirects_reach_the_page():
    sys.path.insert(0, str(SCRIPTS))
    try:
        import crawl_audit
    finally:
        sys.path.remove(str(SCRIPTS))
    hops = {"http://www.example.com/": "https://www.example.com/", "https://www.example.com/": "https://example.com/"}
    cr = crawl_audit.Crawler(types.SimpleNamespace(delay=0, prospect=False))
    cr.request = lambda u: (301, b"", {"location": hops[u]}, 1) if u in hops else (200, b"page", {}, 1)
    r = cr.get("http://www.example.com/")
    assert (r["status"], r["final"], r["loop"], len(r["chain"])) == (200, "https://example.com/", False, 2), r


@test
def p1_redirected_robots_and_sitemap_are_followed():
    routes = {"/robots.txt": {"status": 301, "location": "/r/robots.txt"}, "/sitemap.xml": {"status": 301, "location": "/r/map.xml"}}
    d = _site(routes)
    (d / "r").mkdir()
    (d / "r" / "robots.txt").write_text("User-agent: *\nDisallow: /contact\n", encoding="utf-8")
    (d / "r" / "map.xml").write_text("<urlset><url><loc>{{BASE}}/hidden/</loc></url></urlset>", encoding="utf-8")
    (d / "hidden").mkdir()
    (d / "hidden" / "index.html").write_text(f"<html><head><title>hidden</title></head><body>{WORDS}</body></html>", encoding="utf-8")
    with FixtureServer(d) as s:
        text, rows = _crawl(s.base)
        assert not any(r["path"].startswith("/contact") for r in s.requests), "robots.txt behind a redirect was ignored"
    assert "1 URL(s) listed on this host" in text and any(r["title"] == "hidden" for r in rows), text


@test
def p2_unread_site_is_an_error_not_a_clean_report():
    for status in (403, 404):
        with FixtureServer(_site({"/": {"status": status, "body": "no"}})) as s:
            text, _ = _crawl(s.base, rc=2, expect=["error: no pages could be read", str(status)], expect_not=["Missing title", "Duplicate titles"])
    _crawl("http://127.0.0.1:9", rc=2, expect=["error: no pages could be read", "no response"], expect_not=["Missing title"])
    with FixtureServer(_site(robots="User-agent: *\nDisallow: /\n")) as s:
        _crawl(s.base, rc=2, expect=["error: no pages could be read", "robots.txt"], expect_not=["Missing title"])


@test
def p2_redirect_to_another_domain_names_it():
    d = _site()
    with FixtureServer(d) as s:
        other = s.base.replace("127.0.0.1", "localhost") + "/new/"
        s.httpd.routes["/"] = {"status": 301, "location": other}
        _crawl(s.base, rc=2, expect=["error: no pages could be read", "redirects to " + other])


@test
def p2_partly_blocked_crawl_says_the_counts_are_incomplete():
    with FixtureServer(_site({"/contact/": {"status": 403, "body": "no"}})) as s:
        text, _ = _crawl(s.base)
    assert "WARNING: 1 of 4 page(s) could not be read" in text, text
    with FixtureServer(_site()) as s:
        assert "could not be read" not in _crawl(s.base)[0]


@test
def p1_resume_works_after_a_redirect():
    with FixtureServer(_site()) as s:
        out = tempdir() / "c"
        run_script("crawl_audit.py", s.base, "--out", out, "--delay", "0", "--max", "3")
        run_script("crawl_audit.py", s.base, "--out", out, "--delay", "0", "--resume", expect=["Resuming: 3 URLs", "4 HTML pages 200 OK"])


HEAD = "date,channel,landing_page,qualified,won,value,status\n"


def _register(*dates):
    f = tempdir() / "leads.csv"
    f.write_text(HEAD + "".join(f"{d},organic,/a/,yes,{'yes' if i == 0 else 'no'},{500 if i == 0 else ''},\n" for i, d in enumerate(dates)), encoding="utf-8")
    return f


def _report(register, *args):
    out = tempdir() / "r.md"
    text = run_script("monthly_report.py", "--business", "Example Plumbing", "--month", "2026-12", "--register", register, "--out", out, *args)
    return text, out.read_text(encoding="utf-8")


@test
def p3_excel_dates_count_in_both_reports():
    for a, b in (("3/12/2026", "9/12/2026"), ("03/12/26", "9-12-2026"), ("3.12.2026", "2026/12/09"), ("3-Dec-26", "9 December 2026"),
                 ("3/12/2026 14:05", "2026-12-09T08:00")):
        reg = _register(a, b, "2026-11-04")
        text, md = _report(reg)
        assert "Enquiries: 2 in 2026-12 against 1 in 2026-11" in md and "WARNING" not in text, (a, b, md[:600])
        run_script("lead_report.py", reg, "--month", "2026-12", expect=["Enquiries           : 2", "$500"], expect_not=["WARNING"])


@test
def p3_unreadable_dates_are_reported_never_dropped_quietly():
    reg = _register("3/12/2026", "12/25/2026", "soon", "")
    with reg.open("a", encoding="utf-8") as f:
        f.write(",,,,,,\n")     # an empty row left by Excel is not a lead
    text, md = _report(reg)
    assert "WARNING: 3 lead(s) have no date this script can read (rows 3, 4, 5)" in text, text
    assert "3 enquiries have no readable date and are not counted" in md, md
    run_script("lead_report.py", reg, "--month", "2026-12", expect=["Enquiries           : 1", "WARNING: 3 lead(s)"])
    run_script("lead_report.py", reg, expect=["Period: all"], expect_not=["no date this script can read"])


@test
def p3_ga4_months_changed_by_excel_still_match():
    f = tempdir() / "ga4.csv"
    f.write_text("month,organic_sessions\nDec-26,321\n202611,654\n", encoding="utf-8")
    _, md = _report(_register("3/12/2026"), "--ga4", f)
    assert "321" in md and "654" in md, md
