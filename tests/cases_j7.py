"""J7: gaps found by checking an outside review against the code. Run: python -I tests/test_scripts.py j7_"""
import datetime, json, sys

from harness import FIXTURES, FixtureServer, ROOT, SCRIPTS, run_script, tempdir, test

sys.path.insert(0, str(SCRIPTS))
import doctor  # noqa: E402
import drop_triage  # noqa: E402
import updates_check  # noqa: E402

J2 = FIXTURES / "j2"
LOG = ROOT / "data" / "google-updates.json"
D = datetime.date


@test
def j7_every_finished_rollout_has_an_end_date():
    data = json.loads(LOG.read_text(encoding="utf-8"))
    checked = D.fromisoformat(data["last_verified"])
    # Every ranking rollout so far finished within 60 days. Without an end date the tools see a one-day update.
    bad = [u["name"] for u in data["updates"] if u["kind"] in updates_check.ROLLOUT_KINDS and not updates_check.not_started(u)
           and D.fromisoformat(u["date"]) >= D(2024, 1, 1) and (checked - D.fromisoformat(u["date"])).days > 60 and not u.get("end_date")]
    assert not bad, f"no end_date: {bad}"
    for u in data["updates"]:
        assert not u.get("end_date") or u["end_date"] >= u["date"], u["name"]


@test
def j7_a_date_inside_a_long_rollout_is_found():
    run_script("updates_check.py", "2026-10-03", "2026-10-04", expect=["September 2026 Spam Update", "2026-09-24 to 2026-10-08"])


@test
def j7_black_friday_dates():
    for y, day in ((2024, 29), (2025, 28), (2026, 27), (2027, 26), (2029, 23)):
        f = D(y, 11, day)
        assert drop_triage.black_friday((f, f)) and drop_triage.black_friday((f + datetime.timedelta(3), f + datetime.timedelta(9))), y
        assert not drop_triage.black_friday((f - datetime.timedelta(9), f - datetime.timedelta(1))), y
        assert not drop_triage.black_friday((f + datetime.timedelta(4), f + datetime.timedelta(9))), y
    assert drop_triage.black_friday((D(2025, 12, 5), D(2026, 11, 27))) and not drop_triage.black_friday((D(2025, 12, 5), D(2026, 11, 26)))


def _triage(before, after, *extra, has=(), no=()):
    run_script("drop_triage.py", J2 / "before.csv", J2 / "after.csv", "--before-start", before[0], "--before-end", before[1],
               "--after-start", after[0], "--after-end", after[1], *extra, expect=has, expect_not=no)


@test
def j7_black_friday_warning_only_when_the_windows_differ():
    word = "holds Black Friday to Cyber Monday"
    _triage(("2026-11-25", "2026-12-01"), ("2026-12-09", "2026-12-15"), has=["only the before window " + word])
    _triage(("2026-11-11", "2026-11-17"), ("2026-11-25", "2026-12-01"), has=["only the after window " + word])
    _triage(("2026-10-07", "2026-10-13"), ("2026-10-14", "2026-10-20"), no=[word])


@test
def j7_last_year_overlap_and_other_reports():
    w = (("2026-11-25", "2026-12-01"), ("2026-12-19", "2026-12-25"))
    note = "last year's weeks (2025-12-20 to 2025-12-26) overlap December 2025 Core Update"
    _triage(*w, "--year-ago", J2 / "year-ago-dip.csv", has=[note, "Manual actions and Security issues"])
    _triage(*w, has=["Manual actions and Security issues"], no=["last year's weeks ("])
    _triage(("2026-04-15", "2026-04-21"), ("2026-04-22", "2026-04-28"), "--year-ago", J2 / "year-ago-dip.csv", no=["last year's weeks ("])


@test
def j7_doctor_says_when_the_update_log_is_old():
    f = tempdir() / "log.json"
    f.write_text('{"last_verified": "2030-03-01"}', encoding="utf-8")
    assert doctor.update_log(f, D(2030, 3, 15)) == "last checked 1 March 2030"
    assert "15 days ago. Run updates_fetch.py" in doctor.update_log(f, D(2030, 3, 16))
    for bad in ("{", "[]", "{}", '{"last_verified": "soon"}'):
        f.write_text(bad, encoding="utf-8")
        assert "could not be read" in doctor.update_log(f, D(2030, 3, 16)), bad
    run_script("doctor.py", expect=["Google update log: last checked "])


@test
def j7_serp_snapshot_note():
    for fixture, wanted in (("j5/short", True), ("j5/empty", False)):
        out = tempdir()
        with FixtureServer(fixture) as s:
            env = {"CLINTON_SEO_LEDGER": str(out / "l.csv"), "SERPAPI_API_KEY": "test", "SERPAPI_BASE": s.base}
            run_script("serp_fetch.py", "--client", "ABC", "--delay", "0", "--keyword", "a", "--out", out / "s.csv", env=env,
                       **{"expect" if wanted else "expect_not": ["one signed-out snapshot"]})

