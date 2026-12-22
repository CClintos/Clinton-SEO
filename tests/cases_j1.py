"""J1: update log phases, rollout overlaps and Australian time."""
import datetime, json, sys
from harness import FIXTURES, ROOT, SCRIPTS, run_script as _run_script, skip, tempdir, test

sys.path.insert(0, str(SCRIPTS))
import _common  # noqa: E402

J1 = FIXTURES / "j1"
CLASH = "cannot be separated"
FROZEN = J1 / "log-2026-12-22.json"   # the live log changes when Google posts, so exact results are tested on this copy


def run_script(name, *args, **kw):
    if name == "updates_check.py" and "--data" not in args:
        args += ("--data", FROZEN)
    return _run_script(name, *args, **kw)


def j1_utc(*a):
    return datetime.datetime(*a, tzinfo=datetime.timezone.utc)


def j1_fmt(d, tz):
    return f"{_common.au_fallback(d, tz):%Y-%m-%d %H:%M %Z}"


@test
def j1_fallback_daylight_saving_starts():
    assert j1_fmt(j1_utc(2026, 10, 3, 15, 59), "sydney") == "2026-10-04 01:59 AEST"
    assert j1_fmt(j1_utc(2026, 10, 3, 16, 0), "sydney") == "2026-10-04 03:00 AEDT"
    assert j1_fmt(j1_utc(2026, 10, 3, 16, 29), "adelaide") == "2026-10-04 01:59 ACST"
    assert j1_fmt(j1_utc(2026, 10, 3, 16, 30), "adelaide") == "2026-10-04 03:00 ACDT"


@test
def j1_fallback_daylight_saving_ends():
    assert j1_fmt(j1_utc(2026, 4, 4, 15, 59), "sydney") == "2026-04-05 02:59 AEDT"
    assert j1_fmt(j1_utc(2026, 4, 4, 16, 0), "sydney") == "2026-04-05 02:00 AEST"
    assert j1_fmt(j1_utc(2026, 4, 4, 16, 30), "adelaide") == "2026-04-05 02:00 ACST"


@test
def j1_fallback_no_daylight_saving():
    for d, day_ in ((j1_utc(2026, 10, 3, 16, 0), "2026-10-04"), (j1_utc(2026, 4, 4, 16, 0), "2026-04-05"), (j1_utc(2027, 1, 1, 16, 0), "2027-01-02")):
        assert j1_fmt(d, "brisbane") == f"{day_} 02:00 AEST"
        assert j1_fmt(d, "perth") == f"{day_} 00:00 AWST"
        assert j1_fmt(d, "utc").endswith("16:00 UTC")


@test
def j1_fallback_matches_zoneinfo():
    try:
        from zoneinfo import ZoneInfo
        zones = {k: ZoneInfo(v) for k, v in _common.TZ_ZONES.items() if k != "utc"}
    except (ImportError, OSError, KeyError):
        skip("no tz database")
    d = j1_utc(2026, 1, 1)
    while d.year < 2028:
        for k, z in zones.items():
            assert _common.au_fallback(d, k).utcoffset() == d.astimezone(z).utcoffset(), (k, d)
        d += datetime.timedelta(minutes=30)


@test
def j1_to_local_without_tz_database():
    import zoneinfo
    real = zoneinfo.ZoneInfo

    def missing(name):
        raise zoneinfo.ZoneInfoNotFoundError(name)
    zoneinfo.ZoneInfo = missing
    try:
        assert f"{_common.to_local(j1_utc(2026, 12, 18, 10, 10)):%H:%M %Z}" == "21:10 AEDT"
    finally:
        zoneinfo.ZoneInfo = real


@test
def j1_parse_when():
    assert _common.parse_when("2026-12-02") == datetime.date(2026, 12, 2)
    assert not isinstance(_common.parse_when("2026-12-02"), datetime.datetime)
    assert _common.parse_when("2026-12-16T16:35:47Z") == _common.parse_when("2026-12-17T03:35:47+11:00") == j1_utc(2026, 12, 16, 16, 35, 47)


@test
def j1_log_entries():
    by = {u["name"]: u for u in json.loads(FROZEN.read_text(encoding="utf-8"))["updates"]}
    dec = by["December 2026 core update"]
    assert dec["started_at"] == "2026-12-02" and dec["disclosed_at"].startswith("2026-12-16T16:35")
    assert dec["preannounced_at"].startswith("2026-11-24") and dec["completed_at"].startswith("2026-12-18")
    jan = by["January 2027 core update preannounced"]
    assert jan["status"] == "preannounced" and jan["kind"] == "core" and "started_at" not in jan and "end_date" not in jan


@test
def j1_live_log_is_valid():
    data = json.loads((ROOT / "data" / "google-updates.json").read_text(encoding="utf-8"))
    by = {u["name"]: u for u in data["updates"]}
    fields = {"status", "preannounced_at", "started_at", "completed_at", "disclosed_at", "overlaps"}
    assert fields <= set(data["_schema_doc"]["updates[]"])
    for u in data["updates"]:
        assert u.get("status") in (None, "preannounced", "rolling_out", "complete"), u
        for f in ("preannounced_at", "started_at", "completed_at", "disclosed_at"):
            if u.get(f):
                _common.parse_when(u[f])
        for other in u.get("overlaps", []):
            assert u["name"] in by[other]["overlaps"], (u["name"], other)


@test
def j1_overlap_warning_early_december():
    out = run_script("updates_check.py", "2026-12-01", "2026-12-10", expect=[
        "December 2026 core update", "December 2026 spam update", CLASH, "(2026-12-08 to 2026-12-09)", "Australia/Sydney",
        "started 2026-12-02 (date only)", "posted by Google 2026-12-17 03:35 AEDT", "completed 2026-12-18 21:10 AEDT"],
        expect_not=["Announced, not started", "January 2027"])
    assert out.count("WARNING:") == 1
    run_script("updates_check.py", "2026-12-01", "2026-12-10", "--kind", "spam", expect=[CLASH])
    run_script("updates_check.py", "2026-12-03", "2026-12-07", expect=["December 2026 core update"], expect_not=[CLASH])


@test
def j1_preannounced_is_not_active():
    out = run_script("updates_check.py", "2026-12-16", "2026-12-22", expect=["Announced, not started", "January 2027", "preannounced 2026-12-17 09:51 AEDT"], expect_not=[CLASH])
    counted, later = out.split("Announced, not started")
    assert "January 2027" not in counted and "December 2026 core update" in counted
    out = run_script("updates_check.py", "2026-12-20", "2027-01-31", "--kind", "core", expect=["0 confirmed update(s)", "Announced, not started", "January 2027"])
    run_script("updates_check.py", "2026-12-20", "2027-01-31", "--kind", "spam", expect_not=["January 2027"])


@test
def j1_time_zone_option():
    run_script("updates_check.py", "2026-11-09", "2026-11-12", "--tz", "perth", expect=["Australia/Perth", "started 2026-11-11 02:06 AWST"])
    run_script("updates_check.py", "2026-11-09", "2026-11-12", "--tz", "utc", expect=["times in UTC", "started 2026-11-10 18:06 UTC"])
    run_script("updates_check.py", "2026-11-09", "2026-11-12", "--tz", "brisbane", expect=["started 2026-11-11 04:06 AEST"])
    run_script("updates_check.py", "2026-11-09", "2026-11-12", "--tz", "adelaide", expect=["started 2026-11-11 04:36 ACDT"])
    run_script("updates_check.py", "2026-11-09", "2026-11-12", "--tz", "mars", rc=2, expect=["invalid choice"])
    # complete at 14:03 UTC on 24 Nov is 25 Nov in Sydney; both dates count
    run_script("updates_check.py", "2026-11-25", "2026-11-25", expect=["November 2026 core update"])
    run_script("updates_check.py", "2026-11-25", "2026-11-25", "--tz", "utc", expect_not=["November 2026 core update"])


@test
def j1_old_entries_still_load():
    run_script("updates_check.py", "2030-03-01", "2030-03-31", "--data", J1 / "old-format.json",
               expect=["2 confirmed update(s)", "2030-03-01 to 2030-03-10", "Example old spam update"],
               expect_not=[CLASH, "third party claim", "Announced, not started"])


@test
def j1_rolling_out_and_local_day():
    run_script("updates_check.py", "2030-06-01", "2030-06-10", "--data", J1 / "rolling.json",
               expect=["Example rolling core update", "still rolling out"], expect_not=[CLASH, "late spam"])
    run_script("updates_check.py", "2030-07-01", "2030-07-02", "--data", J1 / "rolling.json", expect=["late spam", CLASH])
    run_script("updates_check.py", "2030-05-01", "2030-05-02", "--data", J1 / "bad-time.json", rc=2, expect=["not an ISO 8601"])


@test
def j1_baseline():
    wanted = ["Pre-update checklist", "last 28 days", "from last year", "gsc_snapshot.py", "seo_diff.py snap", "--history", "leads", "owner agrees"]
    run_script("updates_check.py", "--baseline", expect=wanted, expect_not=["confirmed update(s)"])
    run_script("updates_check.py", "2026-12-16", "2026-12-22", "--baseline", expect=wanted + ["confirmed update(s)"])
    run_script("updates_check.py", "2026-12-16", "2026-12-22", expect_not=["Pre-update checklist"])
    run_script("updates_check.py", rc=2, expect=["Usage:"])


@test
def j1_preannounced_without_status():
    out = run_script("updates_check.py", "2030-01-01", "2030-12-31", "--data", J1 / "no-status.json",
                     expect=["1 confirmed update(s)", "Announced, not started", "Example announced only"], expect_not=[CLASH])
    counted, later = out.split("Announced, not started")
    assert "Example begun" in counted and "Example announced only" in later


@test
def j1_bad_data_files():
    d = tempdir()
    for name, body in (("empty.json", b""), ("list.json", b"[]"), ("no-updates.json", b"{}"),
                       ("no-name.json", b'{"updates": [{"date": "2030-01-01"}]}'), ("cp1252.json", b'{"updates": [], "x": "\x97"}')):
        (d / name).write_bytes(body)
        run_script("updates_check.py", "2030-01-01", "2030-01-02", "--data", d / name, rc=2, expect=["error:"], expect_not=["Traceback"])


@test
def j1_bad_days():
    for n in ("-1", "999999999", "1000000"):
        run_script("updates_check.py", "--around", "2026-12-01", "--days", n, rc=2, expect=["--days"], expect_not=["Traceback"])
    run_script("updates_check.py", "--around", "2026-12-08", "--days", "0", expect=["December 2026 spam update"])
