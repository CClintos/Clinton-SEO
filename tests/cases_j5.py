"""J5: search result depth. Offline, against the fixture server."""
import csv

from harness import FixtureServer, run_script, tempdir, test


def _run(fixture, *args, rc=0, **kw):
    out = tempdir()
    led = out / "ledger.csv"
    with FixtureServer(fixture) as s:
        env = {"CLINTON_SEO_LEDGER": str(led), "SERPAPI_API_KEY": "test", "SERPAPI_BASE": s.base,
               "SERPER_API_KEY": "test", "SERPER_BASE": s.base}
        text = run_script("serp_fetch.py", "--client", "ABC", "--delay", "0", "--out", out / "s.csv", *args, rc=rc, env=env, **kw)
        sent = len(s.requests)
    with open(out / "s.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(led, newline="", encoding="utf-8") as f:
        used = sum(int(r["calls"]) for r in csv.DictReader(f))
    assert used == sent, (used, sent)
    return text, rows, used


@test
def j5_deep_run_warns_and_records_depth_reached():
    text, rows, used = _run("j5/short", "--keyword", "blocked drain", "--depth", "40",
                            expect=["may return nothing", "not checked beyond position 33"], expect_not=["not ranking"])
    assert text.index("warning: depth 40") < text.index("saved "), text
    assert "up to 1 of these 4" in text and used == 4, text
    assert list(rows[0])[:5] == ["keyword", "rank", "url", "title", "snippet"], rows[0]
    assert {r["depth_checked"] for r in rows} == {"33"}, rows


@test
def j5_short_serper_response_gets_the_note_without_the_warning():
    _, rows, used = _run("j5/short", "--backend", "serper", "--keyword", "blocked drain",
                         expect=["not checked beyond position 2"], expect_not=["warning:"])
    assert used == 1 and [r["depth_checked"] for r in rows] == ["2", "2"], rows


@test
def j5_full_depth_has_no_note():
    _run("j5/short", "--keyword", "blocked drain", "--depth", "3", expect_not=["not checked", "warning:"])


@test
def j5_depth_30_does_not_warn():
    _run("j5/short", "--keyword", "blocked drain", "--depth", "30", expect_not=["warning:"])


@test
def j5_empty_page_is_not_checked_rather_than_failed():
    _, rows, used = _run("j5/empty", "--keyword", "a", "--keyword", "b", expect=["a: asked for 10, not checked beyond position 0",
                         "b: asked for 10, not checked beyond position 0"], expect_not=["error:"])
    assert rows == [] and used == 2


@test
def j5_depth_below_1_is_refused_before_any_search():
    out = tempdir()
    led = out / "ledger.csv"
    with FixtureServer("j5/short") as s:
        env = {"CLINTON_SEO_LEDGER": str(led), "SERPAPI_API_KEY": "test", "SERPAPI_BASE": s.base}
        for depth in ("0", "-10"):
            run_script("serp_fetch.py", "--client", "ABC", "--keyword", "a", "--depth", depth, "--out", out / "s.csv",
                       rc=2, env=env, expect=["must be 1 or more"])
        assert not s.requests and not led.exists() and not (out / "s.csv").exists()


@test
def j5_failed_keyword_is_noted_as_not_checked():
    _, rows, used = _run("j5/fail", "--keyword", "a", "--keyword", "caf\u00e9 \u6c34", "--depth", "40", rc=1,
                         expect=["2 keyword(s) failed", "a: asked for 40, not checked beyond position 0"], expect_not=["not ranking"])
    assert rows == [] and used == 2
