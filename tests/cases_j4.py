"""J4 tests: query length buckets and the parts split in gsc_opportunities.py."""
import re
from harness import FIXTURES, run_script, tempdir, test

J4 = FIXTURES / "j4"


def _table(out, start=0):
    """{label: [columns]} from the first table after position start."""
    rows = {}
    for line in out[start:].splitlines():
        m = re.match(r"(1 to 3 words|4 to 6 words|7 to 9 words|10 or more words|no query text|Total)\s+(.*)", line)
        if m and m.group(1) not in rows:
            rows[m.group(1)] = m.group(2).split()
    return rows


@test
def j4_word_count_boundaries():
    for words, label in ((3, "1 to 3"), (4, "4 to 6"), (6, "4 to 6"), (7, "7 to 9"), (9, "7 to 9"), (10, "10 or more")):
        f = tempdir() / "q.csv"
        f.write_text("Top queries,Clicks,Impressions,CTR,Position\n" + " ".join(["word"] * words) + ",1,10,10%,3\n", encoding="utf-8")
        t = _table(run_script("gsc_opportunities.py", f, "--mode", "query-length"))
        hit = [k for k, v in t.items() if k != "Total" and v[0] == "1"]
        assert hit == [label + " words"], (words, hit)


@test
def j4_bucket_totals_equal_file_total():
    out = run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", expect=["rare queries", "understated"])
    t = _table(out)
    parts = [v for k, v in t.items() if k != "Total"]
    for i, total in ((0, 7), (1, 32), (2, 540)):
        assert sum(int(v[i]) for v in parts) == int(t["Total"][i]) == total, (i, t)
    # 4 to 6 words: (100 x 8 + 100 x 10) / 200 = 9.0, CTR 10 / 200
    assert t["4 to 6 words"] == ["2", "10", "200", "5.0%", "9.0"], t


@test
def j4_brand_left_out_and_reported():
    out = run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--brand", "ace",
                     expect=["Brand rows left out: 1 (clicks 9, impressions 20)"])
    assert _table(out)["Total"][:3] == ["6", "23", "520"]


@test
def j4_compare_shows_change():
    out = run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--compare", J4 / "previous.csv",
                     expect=["Change against previous.csv"])
    t = _table(out, out.index("Change against"))
    assert t["1 to 3 words"] == ["+1", "+11", "+60", "+3.6", "-1.3"], t["1 to 3 words"]
    assert t["10 or more words"][:3] == ["+1", "+0", "+30"] and t["10 or more words"][3] == "n/a", t


@test
def j4_page_query_json_weighted_position():
    out = run_script("gsc_opportunities.py", J4 / "page-query.json", "--mode", "query-length", expect=["added together per query"])
    t = _table(out)
    assert t["4 to 6 words"] == ["1", "3", "40", "7.5%", "4.0"], t


@test
def j4_parts_are_questions_with_leftovers():
    out = run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--parts",
                     expect=["word-list guess", "Pages are not scored", "with 7 or more words", "Price: how much; cost.", "Timing: today.",
                             "Service: repair.", "Condition: leaking.", "Not classified: hot, water, parramatta", "Do not build a page per query"])
    assert "Place:" not in out, "an unknown suburb must stay unclassified, not be guessed"
    run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--parts", "--places", "Parramatta",
               "--services", "hot water", expect=["Place: parramatta.", "Service: hot water; repair."])


@test
def j4_parts_condition_comparison_place():
    f = tempdir() / "q.csv"
    f.write_text("Top queries,Clicks,Impressions,CTR,Position\nrepair or replace heater after power outage near me 2150,0,10,0%,9\n", encoding="utf-8")
    run_script("gsc_opportunities.py", f, "--mode", "query-length", "--parts",
               expect=["Comparison: or.", "Condition: after power outage.", "Place: near me; 2150.", "Service: repair; replace.", "Not classified: heater"])


@test
def j4_option_errors():
    run_script("gsc_opportunities.py", J4 / "current.csv", "--parts", rc=2, expect=["need --mode query-length"])
    f = tempdir() / "Pages.csv"
    f.write_text("Top pages,Clicks,Impressions,CTR,Position\nhttps://example.com.au/,1,10,10%,3\n", encoding="utf-8")
    run_script("gsc_opportunities.py", f, "--mode", "query-length", rc=2, expect=["needs rows with a query"])
    run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--compare", f, rc=2, expect=["no rows with a query"])


def _queries(*lines, header="Top queries,Clicks,Impressions,CTR,Position", name="q.csv"):
    f = tempdir() / name
    f.write_text("\n".join((header,) + lines) + "\n", encoding="utf-8")
    return f


def _parts(query):
    return run_script("gsc_opportunities.py", _queries(f"{query},0,10,0%,9"), "--mode", "query-length", "--parts", "--min-words", "1")


@test
def j4_numbers_are_not_postcodes_without_a_cue():
    for query in ("how to upgrade windows server 2019", "what size is a 5000 litre tank", "plumber prices sydney 2026",
                  "house built in 1995 needs rewiring"):
        out = _parts(query)
        assert not re.search(r"Place: [^.]*\d{4}", out), (query, out)
    for query, place in (("plumber in 2150", "2150"), ("plumber postcode 2000", "2000"), ("plumber sydney 2000", "sydney; 2000"),
                         ("plumber 2010 nsw", "2010; nsw")):
        out = _parts(query)
        assert f"Place: {place}." in out, (query, out)


@test
def j4_how_much_is_price_only_in_price_questions():
    out = _parts("how much water does a tank hold")
    assert "Price:" not in out and "much, water" in out, out
    for query in ("how much to replace a tap", "a new tap is how much"):
        assert "Price: how much." in _parts(query), query


@test
def j4_parts_punctuation_condition_and_it_support():
    out = _parts("hot water not working in blacktown - \u201chelp\u201d \u2192")
    assert "Condition: not working." in out and "Not classified: hot, water, blacktown, help." in out, out
    assert "Service: it support." in _parts("who does it support for dentists")


@test
def j4_wrong_shape_exports_fail():
    no_imp = _queries("abc def,3", header="Top queries,Position", name="m.csv")
    run_script("gsc_opportunities.py", no_imp, "--mode", "query-length", rc=2, expect=["no impressions"])
    run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--compare", no_imp, rc=2,
               expect=["--compare export has no impressions"])
    urls = tempdir() / "p.json"
    urls.write_text('{"rows": [{"keys": ["https://example.com.au/"], "clicks": 1, "impressions": 9, "position": 2}]}', encoding="utf-8")
    run_script("gsc_opportunities.py", urls, "--mode", "query-length", rc=2, expect=["URLs where queries should be"])
    for empty in (_queries(), _queries(header="")):
        run_script("gsc_opportunities.py", empty, "--mode", "query-length", rc=2, expect=["needs rows with a query"])


@test
def j4_compare_reports_brand_and_page_split():
    run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--compare", J4 / "page-query.json",
               "--brand", "drain", expect=["left out of the previous export: 1 (clicks 0, impressions 60)", "not like for like"])
    out = run_script("gsc_opportunities.py", J4 / "current.csv", "--mode", "query-length", "--compare", J4 / "previous.csv")
    assert "like for like" not in out
