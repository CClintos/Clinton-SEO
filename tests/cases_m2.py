"""Tests for WP M2: the fictional MSP example runs through J3, J4 and the monthly report. Standard library only."""
import csv, re
from harness import ROOT, run_script, tempdir, test

EX = ROOT / "examples" / "fictional-au-msp"
IN = EX / "report-inputs"
CLEAN = EX / "site" / "managed-it-support.html"
DATED = EX / "site" / "microsoft-365-support.html"
QUERIES = IN / "queries-2026-11.csv"


@test
def m2_freshness_reports_only_the_dated_page():
    out = run_script("freshness_audit.py", CLEAN, DATED, "--today", "2026-12-22", rc=1,
                     expect=["2 page(s)", "2 finding(s)", "[F2]", "[F4]", "2024 guide"])
    assert "managed-it-support" not in out, out
    run_script("freshness_audit.py", CLEAN, "--today", "2026-12-22", expect=["0 finding(s)"])


@test
def m2_query_length_buckets_add_up():
    out = run_script("gsc_opportunities.py", QUERIES, "--mode", "query-length", "--brand", "quillfern", "--parts",
                     "--places", "exampleton,sampleford", "--services", "microsoft 365,managed it",
                     expect=["Brand rows left out: 1", "Place: exampleton", "Price:", "Condition:"])
    rows = {name: [int(v) for v in re.search(rf"(?m)^{name} +(\d+) +(\d+) +(\d+)", out).groups()]
            for name in ("1 to 3 words", "4 to 6 words", "7 to 9 words", "10 or more words", "Total")}
    total = rows.pop("Total")
    assert total == [sum(col) for col in zip(*rows.values())], rows
    assert rows["10 or more words"][0] >= 5, rows
    with open(QUERIES, encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    long_queries = [r for r in data if len(r["Top queries"].split()) >= 10]
    assert rows["10 or more words"][0] == len(long_queries)
    assert total[0] == len(data) - 1


@test
def m2_monthly_report_matches_a_fresh_build():
    out = tempdir() / "monthly-report.md"
    run_script("monthly_report.py", "--business", "Quillfern Office IT (fictional)", "--month", "2026-11",
               "--register", IN / "leads.csv", "--gsc-archive", IN / "gsc", "--site", "example-msp", "--gbp", IN / "gbp.csv",
               "--ga4", IN / "ga4.csv", "--notes", IN / "notes.json", "--out", out)
    for name in ("monthly-report.md", "monthly-report.svg"):
        built = (out.parent / name).read_text(encoding="utf-8").splitlines()
        assert built == (EX / name).read_text(encoding="utf-8").splitlines(), name + " is stale: rebuild it (see the README)"
    text = out.read_text(encoding="utf-8")
    assert "10 in 2026-11 against 6 in 2026-10" in text and "no data" not in text.split("## Honest notes")[0]
    assert "n/a" not in (out.parent / "monthly-report.svg").read_text(encoding="utf-8")


@test
def m2_sprint_plan_values_match_the_register():
    out = run_script("lead_report.py", IN / "leads.csv")
    plan = (EX / "sprint-plan.md").read_text(encoding="utf-8")
    for page, label in (("/managed-it-support/", "/managed-it-support/"), ("/", "/ (home)"),
                        ("/microsoft-365-support/", "/microsoft-365-support/"), ("/backup-recovery/", "/backup-recovery/")):
        enq, won, revenue = re.search(rf"(?m)^  {re.escape(page)} +enq +(\d+) +qual +\d+ +won +(\d+) +\$([\d,]+)", out).groups()
        value = round(int(revenue.replace(",", "")) / int(enq))
        assert f"| {label} | {enq} | {won} | ${revenue} | ${value:,} |" in plan, (page, enq, won, revenue, value)


@test
def m2_register_is_redacted():
    with open(IN / "leads.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert not {"notes", "message", "comments", "email", "phone"} & set(rows[0])
    for r in rows:
        assert re.fullmatch(r"id-[0-9a-f]{8}", r["contact_name"]), r
        assert re.fullmatch(r"\d{4}-\d\d-\d\d", r["date"]), r


@test
def m2_readme_lists_every_file_and_no_dashes():
    readme = (EX / "README.md").read_text(encoding="utf-8")
    for p in EX.rglob("*"):
        if p.is_file():
            assert (p.name in readme), p.name
            text = p.read_text(encoding="utf-8")
            assert chr(0x2013) not in text and chr(0x2014) not in text, p.name
