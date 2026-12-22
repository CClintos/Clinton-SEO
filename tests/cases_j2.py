"""J2: drop triage traps for December and January."""
from harness import FIXTURES, ROOT, run_script, tempdir, test

J2 = FIXTURES / "j2"
SEASON = "touches 20 December to 31 January"
LENGTH = "differ in length"
MIX = "different weekday mixes"
UNCHECKED = "Window length and weekday mix not checked"
BRAND = "under the brand filter only, not in total clicks"
WAIT = "WAIT: the after period"


def j2_run(before=None, after=None, *extra, has=(), no=(), rc=0):
    args = [J2 / "before.csv", J2 / "after.csv", "--data", J2 / "updates.json"]
    for name, w in (("before", before), ("after", after)):
        if w:
            args += [f"--{name}-start", w[0], f"--{name}-end", w[1]]
    return run_script("drop_triage.py", *args, *extra, rc=rc, expect=has, expect_not=no)


@test
def j2_season_warning():
    j2_run(("2030-11-18", "2030-12-01"), ("2030-12-16", "2030-12-29"), has=[SEASON, "--year-ago FILE"])
    j2_run(None, ("2030-12-14", "2030-12-20"), has=[SEASON])
    j2_run(None, ("2031-01-31", "2031-02-06"), has=[SEASON])
    j2_run(("2031-01-06", "2031-01-19"), ("2031-02-17", "2031-03-02"), has=[SEASON])
    j2_run(("2030-12-06", "2030-12-12"), ("2030-12-13", "2030-12-19"), no=[SEASON])
    j2_run(("2031-02-01", "2031-02-07"), ("2031-02-08", "2031-02-14"), no=[SEASON])


@test
def j2_window_length_and_weekdays():
    j2_run(("2030-02-04", "2030-02-17"), ("2030-04-01", "2030-04-13"), has=[LENGTH, "(14 days before, 13 after)"], no=[MIX, UNCHECKED])
    # ten days from a Monday against ten days from a Thursday
    j2_run(("2030-02-04", "2030-02-13"), ("2030-04-04", "2030-04-13"), has=[MIX], no=[LENGTH])
    j2_run(("2030-02-04", "2030-02-17"), ("2030-04-04", "2030-04-17"), no=[MIX, LENGTH, UNCHECKED])
    j2_run(None, ("2030-04-01", "2030-04-14"), has=[UNCHECKED], no=[MIX, LENGTH])
    j2_run(has=[UNCHECKED, "Add --after-start"], no=[SEASON, BRAND, WAIT])


@test
def j2_branded_filter_note():
    link = "https://support.google.com/webmasters/answer/6211453"
    j2_run(("2026-11-07", "2026-11-20"), ("2026-12-05", "2026-12-18"), has=[BRAND, link])
    j2_run(None, ("2026-12-01", "2026-12-14"), has=[BRAND])
    j2_run(("2026-11-01", "2026-11-14"), ("2026-11-15", "2026-11-28"), no=[BRAND])
    j2_run(("2026-12-05", "2026-12-11"), ("2026-12-12", "2026-12-18"), no=[BRAND])


@test
def j2_wait_note():
    for w in (("2030-03-01", "2030-03-07"), ("2030-03-11", "2030-03-17")):
        j2_run(None, w, has=[WAIT, "Example March core update"])
    for w in (("2030-02-01", "2030-02-14"), ("2030-03-12", "2030-03-18"), ("2030-05-01", "2030-05-14"), ("2030-06-01", "2030-06-14")):
        j2_run(None, w, no=[WAIT])
    j2_run(None, ("2030-09-01", "2030-09-14"), has=[WAIT, "Example rolling spam update"])


@test
def j2_christmas_dip_is_similar_to_last_year():
    w = (("2030-11-18", "2030-12-01"), ("2030-12-23", "2031-01-05"))
    out = j2_run(*w, "--year-ago", J2 / "year-ago-dip.csv",
                 has=["on period before", "on last year", "similar to last year", "the season may explain the fall", "Read the last-year column", "-39.0%", "+1.7%"],
                 no=["down on last year", "--year-ago FILE"])
    assert out.index("similar to last year") < out.index("Biggest losers") < out.index("Check before blaming Google") < out.index("Google updates around")
    assert max(len(x) for x in out.splitlines() if x.startswith("   WARNING")) <= 200
    j2_run(*w, "--year-ago", J2 / "year-ago-busy.csv", has=["down on last year too"], no=["similar to last year"])
    j2_run(*w, no=["on last year", "similar to last year"])


@test
def j2_bad_input():
    j2_run(None, ("2030-03-10", "2030-03-01"), has=["before --after-start"], rc=2, no=["Traceback"])
    j2_run(None, ("soon", "2030-03-01"), has=["YYYY-MM-DD"], rc=2, no=["Traceback"])
    j2_run(None, None, "--before-start", "2030-01-01", has=["--before-end"], rc=2, no=["Traceback"])
    j2_run(None, None, "--year-ago", J2 / "missing.csv", has=["error:"], rc=2, no=["Traceback"])


@test
def j2_empty_and_odd_files():
    d = tempdir()
    for name, text, msg in (("empty.csv", "", "is empty"), ("header.csv", "Top pages,Clicks,Impressions\n", "is empty"),
                            ("odd.json", "[1]", "not a list of Search Console rows"), ("rows.json", '{"rows": 3}', "not a list of Search Console rows")):
        (d / name).write_text(text, encoding="utf-8")
        j2_run(None, None, "--year-ago", d / name, has=[msg], no=["Traceback"], rc=2)
    (d / "log.json").write_text("{", encoding="utf-8")
    out = run_script("drop_triage.py", J2 / "before.csv", J2 / "after.csv", "--data", d / "log.json",
                     "--after-start", "2030-04-01", "--after-end", "2030-04-14", rc=2, expect=["cannot read"], expect_not=["Traceback"])
    assert "Coverage:" not in out


@test
def j2_last_year_wording_and_boundary():
    d = tempdir()
    def csv_of(name, clicks):
        (d / name).write_text(f"Top pages,Clicks,Impressions\nhttps://example.com.au/caf\u00e9,{clicks},1000\n", encoding="utf-8")
        return d / name
    def go(before, after, year_ago, has, no=()):
        run_script("drop_triage.py", csv_of("b.csv", before), csv_of("a.csv", after), "--year-ago", csv_of("y.csv", year_ago), expect=has, expect_not=no)
    go(200, 77, 70, ["similar to last year"])   # exactly 10% up
    go(100, 78, 70, ["up on last year", "may still be seasonal"])
    go(50, 100, 70, ["up on last year"], ["seasonal", "fall on the period before"])
    go(50, 60, 100, ["down on last year. Keep working"], ["too"])


@test
def j2_branded_note_covers_last_year():
    w = (("2027-02-01", "2027-02-14"), ("2027-03-01", "2027-03-14"))
    j2_run(*w, "--year-ago", J2 / "year-ago-dip.csv", has=[BRAND])
    j2_run(*w, no=[BRAND])
    j2_run(("2028-02-07", "2028-02-20"), ("2028-03-06", "2028-03-19"), "--year-ago", J2 / "year-ago-dip.csv", no=[BRAND])


@test
def j2_template_lines():
    t = (ROOT / "templates" / "traffic-drop-triage.md").read_text(encoding="utf-8")
    for s in ("Public holidays", "closure", "Ad spend paused", "Stock or booking limits", "web / images / Discover / AI features / Maps"):
        assert s in t, s
    assert t.index("Public holidays") < t.index("**Core update?**")
    assert chr(0x2013) not in t and chr(0x2014) not in t
