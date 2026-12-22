"""J3: freshness_audit.py and the snapshot fingerprint in seo_diff.py."""
import json

from harness import FIXTURES, FixtureServer, run_script, tempdir, test

J3 = FIXTURES / "j3"
TODAY = "2026-12-22"
DRAINS = (J3 / "drains.html").read_text(encoding="utf-8")


def j3_audit(*args, rc=0, **kw):
    return run_script("freshness_audit.py", *args, "--today", TODAY, rc=rc, **kw)


def j3_page(d, html, name="p.html"):
    f = d / name
    f.write_text(html, encoding="utf-8")
    return f


def j3_html(body="<p>Plain text.</p>", title="Help", h1="Help", ld=None, head=""):
    block = f'<script type="application/ld+json">{json.dumps(ld)}</script>' if ld else ""
    return f"<!DOCTYPE html><html><head><title>{title}</title>{head}{block}</head><body><main><h1>{h1}</h1>{body}</main></body></html>"


def j3_history(before, after, taken="2025-10-01T00:00:00+00:00", strip=()):
    """Snapshot `before`, back-date it, then leave `after` as the live page. Returns (page, history folder)."""
    d = tempdir()
    page = j3_page(d, before)
    run_script("seo_diff.py", "snap", page, "--history", d / "h")
    f = next((d / "h").glob("*.json"))
    h = json.loads(f.read_text(encoding="utf-8"))
    for s in h["snapshots"]:
        s["taken"] = taken
        for k in strip:
            s.pop(k, None)
    f.write_text(json.dumps(h), encoding="utf-8")
    page.write_text(after, encoding="utf-8")
    return page, d / "h"


@test
def j3_clean_site_has_no_findings():
    c = J3 / "clean"
    j3_audit(c / "index.html", c / "drains.html", c / "news-2024.html", "--sitemap", c / "sitemap.xml",
             expect=["0 finding(s)"], expect_not=["[F", "penalty"])


@test
def j3_f1_date_moved_text_same():
    after = DRAINS.replace("3 March 2026", "1 December 2026").replace('"2026-03-03"', '"2026-12-01"')
    page, hist = j3_history(DRAINS, after)
    out = j3_audit(page, "--history", hist, rc=1, expect=["[F1]", "date moved", "misleads readers", "2026-03-03 -> 2026-12-01"])
    assert "change the date" not in out.lower() and "penalty" not in out.lower(), out


@test
def j3_f1_quiet_on_real_changes():
    moved = DRAINS.replace("3 March 2026", "1 December 2026").replace('"2026-03-03"', '"2026-12-01"')
    for after in (moved.replace("</main>", "<p>Since spring we also reline old clay pipes, which avoids digging up a driveway or garden in most yards.</p></main>"),
                  moved.replace("Do not pour", "Never pour").replace("One slow fixture", "A single slow fixture").replace("A licensed plumber", "Your plumber"),
                  moved.replace("Water takes longer", "After 45 seconds water still takes longer"),          # a new figure
                  DRAINS.replace("Do not pour", "Never pour")):                                              # date did not move
        page, hist = j3_history(DRAINS, after)
        j3_audit(page, "--history", hist, expect_not=["[F1]"])
    # menu and footer changes are not content, so they do not hide a date bump
    page, hist = j3_history(DRAINS, moved.replace("Copyright 2019", "Copyright 2026").replace(">Home<", ">Start here<"))
    j3_audit(page, "--history", hist, rc=1, expect=["[F1]"])


@test
def j3_f1_old_snapshots_say_not_enough_history():
    after = DRAINS.replace("3 March 2026", "1 December 2026").replace('"2026-03-03"', '"2026-12-01"')
    page, hist = j3_history(DRAINS, after, strip=("main", "dates"))
    j3_audit(page, "--history", hist, expect=["F1 not checked", "not enough history"], expect_not=["[F1]"])
    # and seo_diff still compares an old snapshot with a new one
    d = tempdir()
    run_script("seo_diff.py", "snap", page, "--history", hist)
    run_script("seo_diff.py", "diff", "--history", hist, expect=["difference(s)"])
    j3_audit(j3_page(d, DRAINS), expect=["F1 not checked", "no --history"])


@test
def j3_snapshot_fingerprint_stores_no_page_text():
    d = tempdir()
    run_script("seo_diff.py", "snap", J3 / "drains.html", "--out", d / "s.json")
    s = next(iter(json.loads((d / "s.json").read_text(encoding="utf-8")).values()))
    assert s["dates"]["ld_mod"] == ["2026-03-03"] and s["dates"]["vis_mod"] == ["2026-03-03"], s["dates"]
    assert s["dates"]["vis_pub"] == [], "the sidebar date is not the page's date"
    assert s["main"]["words"] > 100 and "plunger" not in json.dumps(s["main"]), s["main"]


@test
def j3_f2_dates_disagree():
    d = tempdir()
    ld = {"@type": "WebPage", "datePublished": "2026-05-01", "dateModified": "2026-09-01"}
    bad = j3_page(d, j3_html("<p>Last updated: 1 June 2026</p>", ld=ld))
    j3_audit(bad, rc=1, expect=["[F2]", "differ by 92 days"])
    early = j3_page(d, j3_html(ld=dict(ld, dateModified="2025-01-01")))
    j3_audit(early, rc=1, expect=["[F2]", "before datePublished"])
    head = '<link rel="canonical" href="https://www.example.com.au/x">'
    sm = j3_page(d, '<urlset><url><loc>https://www.example.com.au/x</loc><lastmod>2026-11-30</lastmod></url></urlset>', "sm.xml")
    j3_audit(j3_page(d, j3_html(ld=ld, head=head)), "--sitemap", sm, rc=1, expect=["[F2]", "sitemap lastmod"])
    # within 7 days, a month-only date, a listing with several dates, and an unlabelled event date are all fine
    for body, mod in (("<p>Last updated: 4 September 2026</p>", "2026-09-01"),
                      ("<p>Updated September 2026</p>", "2026-09-20"),
                      ("<p>Updated 1 May 2026</p><p>Updated 1 July 2026</p>", "2026-09-01"),
                      ("<p>Our open day is <time datetime='2027-03-01'>1 March 2027</time>.</p>", "2026-09-01")):
        j3_audit(j3_page(d, j3_html(body, ld=dict(ld, dateModified=mod))), expect=["0 finding(s)"])


@test
def j3_f2_australian_dates_and_ambiguity():
    d = tempdir()
    ld = {"@type": "WebPage", "dateModified": "2026-04-03"}
    j3_audit(j3_page(d, j3_html("<p>Updated 03/04/2026</p>", ld=ld)), expect=["0 finding(s)"])          # 3 April, day first
    j3_audit(j3_page(d, j3_html("<p>Updated 25/04/2026</p>", ld=ld)), rc=1, expect=["[F2]"], expect_not=["ambiguous"])
    j3_audit(j3_page(d, j3_html("<p>Updated 03/08/2026</p>", ld=ld)), rc=1, expect=["ambiguous: 2026-08-03 or 2026-03-08; read day first"])


@test
def j3_f3_future_dates():
    d = tempdir()
    bad = j3_page(d, j3_html("<p>Published 2 February 2027</p>"))
    j3_audit(bad, rc=1, expect=["[F3]", "future date", "rate fake dates Low or Lowest"])
    # ambiguous with one past reading (1 December 2026 or 12 January 2026) is not reported
    for body in ("<p>Published 22 December 2026</p>", "<p>Published 01/12/2026</p>", "<p>The next intake starts 2 February 2027.</p>"):
        j3_audit(j3_page(d, j3_html(body)), expect=["0 finding(s)"])


@test
def j3_f4_stale_years():
    d = tempdir()
    for title, body in (("Hot water guide 2024", "<p>Text.</p>"), ("Costs", "<p>Our prices for 2025 are below.</p>"),
                        ("Help", "<p>Read the 2024 buying guide.</p>")):
        j3_audit(j3_page(d, j3_html(body, title=title)), rc=1, expect=["[F4]", "old year"])
    fine = ["<p>Founded in 2009. Call 02 5550 2024.</p>", "<p>The Privacy Act 1988 and the Cyber Security Act 2024 guide our work.</p>",
            "<p>Copyright 2019 Example. © 2020 rates reserved.</p>", "<p>Our Windows Server 2019 guide still applies.</p>",
            "<p>In 2023 costs rose sharply.</p>", "<p>Prices rose from 2025 rates to the 2026 price list.</p>",
            "<p>The 2025-26 price list ran to June, and the 2026-27 price list is current.</p>", "<p>Updated 3 May 2024 prices may vary.</p>",
            "<p>We have helped since 2012 with 2,000 jobs.</p>"]
    for body in fine:
        j3_audit(j3_page(d, j3_html(body, title="Privacy Act 1988 help")), expect=["0 finding(s)"])
    for title in ("Plumber Mascot 2020", "Plumbing Sydney NSW 2000 prices", "Example Plumbing, Est. 2012 | Price guide",
                  "Our 2023 year in review"):
        j3_audit(j3_page(d, j3_html(title=title, h1=title)), expect=["0 finding(s)"])
    # a customer's review date is not the page's review date
    ld = {"@type": "WebPage", "dateModified": "2026-09-01"}
    j3_audit(j3_page(d, j3_html('<div class="testimonials"><p>Reviewed on 3 May 2024</p></div>', ld=ld)), expect=["0 finding(s)"])


@test
def j3_f4_and_f7_skip_archives():
    d = tempdir()
    body, title = "<p>Our prices for 2024.</p>", "2024 price guide"
    j3_audit(j3_page(d, j3_html(body, title, head='<link rel="canonical" href="https://www.example.com.au/news/prices">')), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html(body, title, head='<link rel="canonical" href="https://www.example.com.au/2024/05/prices">')), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html(body, title, ld={"@type": "BlogPosting", "author": "Jordan Sample"})), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html(body, "Case study 2024")), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html(body, title), "old-rates.html"), "--archive-pattern", "old-", expect=["0 finding(s)"])


@test
def j3_f5_same_date_everywhere():
    d = tempdir()

    def sitemap(dates):
        return j3_page(d, "<urlset>" + "".join(f"<url><loc>https://www.example.com.au/{i}</loc><lastmod>{x}</lastmod></url>"
                                                for i, x in enumerate(dates)) + "</urlset>", "sm.xml")
    page = j3_page(d, j3_html())
    j3_audit(page, "--sitemap", sitemap(["2026-12-01"] * 9 + ["2026-01-01"]), rc=1, expect=["[F5]", "9 of 10", "automatic bump", "heuristics"])
    j3_audit(page, "--sitemap", sitemap(["2026-12-01"] * 7 + ["2026-01-01"] * 3), expect=["0 finding(s)"])
    j3_audit(page, "--sitemap", sitemap(["2026-12-01"] * 9), expect=["0 finding(s)"])
    pages = [j3_page(d, j3_html(ld={"@type": "WebPage", "dateModified": "2026-12-01"}), f"{i}.html") for i in range(10)]
    j3_audit(*pages, rc=1, expect=["[F5]", "10 of 10 page dateModified"])


@test
def j3_f6_authors():
    d = tempdir()
    art = {"@type": "Article", "headline": "x"}
    j3_audit(j3_page(d, j3_html(ld=art)), rc=1, expect=["[F6]", "no named author"])
    j3_audit(j3_page(d, j3_html(ld=dict(art, author={"@id": "#nobody"}))), rc=1, expect=["no named author"])
    j3_audit(j3_page(d, j3_html(ld=dict(art, author={"@id": "https://example.com.au/#business"}))), expect=["0 finding(s)"])
    graph = {"@graph": [dict(art, author={"@id": "#j"}), {"@type": "Person", "@id": "#j", "name": "Jordan Sample"}]}
    for html in (j3_html(ld=dict(art, author={"@type": "Person", "name": "Jordan Sample"})), j3_html(ld=graph),
                 j3_html("<p>By Jordan Sample</p>", ld=art), j3_html(ld=art, head='<meta name="author" content="Jordan Sample">'),
                 j3_html()):                                   # not an article
        j3_audit(j3_page(d, html), expect=["0 finding(s)"])


@test
def j3_f6_links_are_opt_in_and_only_404_is_broken():
    d = tempdir()
    with FixtureServer("j3") as s:
        s.httpd.routes.update({"/gone": {"status": 404, "body": "no"}, "/blocked": {"status": 403, "body": "no"},
                               "/busy": {"status": 429, "body": "no"}, "/ok": {"status": 200, "body": "yes"}})
        links = "".join(f'<a href="{s.url(p)}">source</a> ' for p in ("/gone", "/blocked", "/busy", "/ok"))
        page = j3_page(d, j3_html(f"<p>{links}<a href='http://127.0.0.1:9/x'>dead host</a></p><nav><a href='{s.url('/gone2')}'>menu</a></nav>"))
        j3_audit(page, expect=["F6 source links not checked", "0 finding(s)"])
        assert not s.requests, "no requests without --check-links"
        out = j3_audit(page, "--check-links", rc=1, expect=["[F6]", "/gone (HTTP 404)", "Could not check 3 link(s)", "HTTP 403", "HTTP 429"])
        broken = next(line for line in out.splitlines() if "broken source" in line)
        assert "/blocked" not in broken and "/busy" not in broken and "127.0.0.1:9/" not in broken, broken
        assert not any(r["path"] == "/gone2" for r in s.requests)


def j3_f7_run(before, after, taken, *extra, rc=0, **kw):
    page, hist = j3_history(before, after, taken)
    return j3_audit(page, "--history", hist, "--gsc", J3 / "gsc.csv", *extra, rc=rc, **kw)


@test
def j3_f7_worth_a_review():
    j3_f7_run(DRAINS, DRAINS, "2025-10-01T00:00:00+00:00", rc=1, expect=["[F7]", "worth a real review", "position 6.2", "2025-10-01"])
    j3_f7_run(DRAINS, DRAINS, "2026-06-01T00:00:00+00:00", expect=["F7 not checked", "not enough history"], expect_not=["[F7]"])
    j3_f7_run(DRAINS.replace("Do not pour", "Never ever pour").replace("One slow fixture", "A single slow drain"), DRAINS,
              "2025-10-01T00:00:00+00:00", expect_not=["[F7]"])
    other = DRAINS.replace("example.com.au/drains", "example.com.au/contact")          # position 3 and few impressions
    j3_f7_run(other, other, "2025-10-01T00:00:00+00:00", expect_not=["[F7]"])
    # a snapshot from before the fingerprint still counts when the whole page text is identical
    page, hist = j3_history(DRAINS, DRAINS, strip=("main", "dates"))
    j3_audit(page, "--history", hist, "--gsc", J3 / "gsc.csv", rc=1, expect=["[F7]"])


@test
def j3_urls_sitemap_csv_and_errors():
    d = tempdir()
    with FixtureServer("j3") as s:
        sm = j3_page(d, f"<urlset><url><loc>{s.url('/drains.html')}</loc></url><url><loc>{s.url('/none')}</loc></url></urlset>", "sm.xml")
        j3_audit("--sitemap", sm, "--delay", "0", expect=["audit of 1 page(s)", "not audited", "HTTP 404"])
        assert all(r["method"] == "GET" for r in s.requests), s.requests
    out = d / "f.csv"
    j3_audit(j3_page(d, j3_html("<p>Published 2 February 2027</p>")), "--out", out, rc=1, expect=["saved"])
    assert out.read_text(encoding="utf-8-sig").splitlines()[0] == "id,url,finding,action"
    j3_audit(d / "missing.html", rc=2, expect=["no page could be read"])
    j3_audit(rc=2)
    j3_audit(J3 / "drains.html", "--history", d / "nope", rc=2, expect=["not a folder"])


@test
def j3_dates_in_prose_and_teasers_are_not_the_page_date():
    d = tempdir()
    ld = {"@type": "WebPage", "datePublished": "2020-01-01", "dateModified": "2026-09-01"}
    for body in ("<p>The new Code, published 5 May 2020, sets out duties.</p>",
                 "<p>The Act (updated 1 July 2024) applies to landlords.</p>",
                 "<article><h2><a href='/news/x'>New van</a></h2><p>Posted 5 May 2024</p></article>"):
        j3_audit(j3_page(d, j3_html(body, ld=ld)), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html("<p>By Jordan Sample, updated 1 May 2026</p>", ld=ld)), rc=1, expect=["[F2]"])


@test
def j3_f4_sizes_and_awards_are_not_years():
    d = tempdir()
    for title in ("Our 2000 litre tank guide", "Our 2000 point checklist", "Winner: Best Plumber 2023"):
        j3_audit(j3_page(d, j3_html(title=title, h1=title)), expect=["0 finding(s)"])
    j3_audit(j3_page(d, j3_html(title="2024 price guide from award winning plumbers")), rc=1, expect=["[F4]"])


@test
def j3_short_pages_are_not_judged_unchanged():
    ld = {"@type": "WebPage", "dateModified": "2026-03-03"}
    shell = j3_html('<div id="app"></div>', ld=ld)
    page, hist = j3_history(shell, shell.replace("2026-03-03", "2026-12-01"))
    j3_audit(page, "--history", hist, expect=["F1 not checked"], expect_not=["[F1]"])
    page, hist = j3_history(shell, shell)
    j3_audit(page, "--history", hist, "--gsc", J3 / "gsc.csv", expect_not=["[F7]"])


@test
def j3_query_strings_are_different_pages():
    d = tempdir()
    base = "https://www.example.com.au/p?id=1"
    sm = j3_page(d, f"<urlset><url><loc>{base}</loc><lastmod>2026-09-01</lastmod></url>"
                    "<url><loc>https://www.example.com.au/p?id=2&amp;x=1</loc><lastmod>2025-01-01</lastmod></url></urlset>", "sm.xml")
    page = j3_page(d, j3_html(ld={"@type": "WebPage", "dateModified": "2026-09-01"}, head=f'<link rel="canonical" href="{base}">'))
    j3_audit(page, "--sitemap", sm, expect=["0 finding(s)"])


@test
def j3_odd_input_gives_a_message_not_a_crash():
    d = tempdir()
    page = j3_page(d, j3_html("<p>Published 2 February 2027</p>"))
    j3_audit(page, "--out", d / "no" / "f.csv", rc=2, expect=["error: --out"], expect_not=["Traceback"])
    j3_audit(page, "--max", "0", rc=2, expect=["--max"])
    j3_audit("http-notes.html", rc=2, expect=["no page could be read"], expect_not=["Traceback"])
    j3_audit(j3_page(d, "", "empty.html"), rc=2, expect=["empty body"])
    nopos = j3_page(d, "Top pages,Clicks,Impressions\nhttps://www.example.com.au/a,1,10\n", "g.csv")
    j3_audit(J3 / "drains.html", "--gsc", nopos, expect=["no position column"])
    art = {"@type": "Article", "headline": "x"}
    for body in ("<p>Posted by Jordan Sample</p>", "<p>Posted 3 May 2026 by Jordan Sample</p>"):
        j3_audit(j3_page(d, j3_html(body, ld=art)), expect=["0 finding(s)"])


@test
def j3_f6_non_ascii_link_is_requested():
    d = tempdir()
    with FixtureServer("j3") as s:
        s.httpd.routes.update({"/caf%C3%A9": {"status": 404, "body": "no"}})
        j3_audit(j3_page(d, j3_html(f"<p><a href='{s.url('/café')}'>source</a></p>")), "--check-links", rc=1, expect=["(HTTP 404)"])
