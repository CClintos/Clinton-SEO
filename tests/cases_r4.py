"""R4: weekly Google update check (scripts/updates_fetch.py and its workflow)."""
import datetime, json, shutil
from harness import FIXTURES, ROOT, run_script, tempdir, test

R4 = FIXTURES / "r4"
FEED = R4 / "incidents.json"
SRC = "https://status.search.google.com/incidents/"
PRE = ("Preannounced the March 2027 core update. This update is scheduled to be released in March 2027.",
       "2027-03-01T17:00:00+00:00")


def r4_log(d, extra=()):
    path = d / "log.json"
    shutil.copy(R4 / "log.json", path)
    if extra:
        data = json.loads(path.read_text(encoding="utf-8"))
        data["updates"] += list(extra)
        path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return path


def r4_incident(posts, name="March 2027 core update", id="abcDEF1234567890", service="Ranking", **kw):
    return {"id": id, "uri": f"incidents/{id}", "external_desc": name, "service_name": service,
            "begin": posts[0][1], "updates": [{"text": t, "when": w} for t, w in reversed(posts)], **kw}


def r4_run(d, incidents, log, *args, **kw):
    feed = d / "feed.json"
    feed.write_text(json.dumps(incidents), encoding="utf-8")
    return run_script("updates_fetch.py", "--feed", feed, "--data", log, *args, **kw)


def r4_entries(path):
    return {u["name"]: u for u in json.loads(path.read_text(encoding="utf-8-sig"))["updates"]}


@test
def r4_saved_feed_gives_the_right_december_dates():
    d = tempdir()
    log = r4_log(d)
    run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write", expect=["changed: true"])
    e = r4_entries(log)
    core = e["December 2026 core update"]
    assert (core["date"], core["started_at"], core["end_date"], core["status"]) == ("2026-12-02", "2026-12-02", "2026-12-18", "complete"), core
    assert core["preannounced_at"].startswith("2026-11-24") and core["disclosed_at"].startswith("2026-12-16"), core
    spam = e["December 2026 spam update"]
    assert (spam["started_at"], spam["end_date"]) == ("2026-12-08", "2026-12-09"), spam
    jan = e["January 2027 core update"]
    assert jan["status"] == "preannounced" and "started_at" not in jan and jan["date"] == "2026-12-16", jan
    assert e["November 2026 core update"]["notes"] == "Hand-written note: keep me."


@test
def r4_dry_run_writes_nothing_and_second_run_is_a_noop():
    d = tempdir()
    log = r4_log(d)
    before = log.read_bytes()
    run_script("updates_fetch.py", "--feed", FEED, "--data", log, expect=["not written"])
    assert log.read_bytes() == before
    out = d / "gh.txt"
    env = {"GITHUB_OUTPUT": str(out)}
    run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write", env=env)
    after = log.read_bytes()
    run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write", env=env, expect=["changed: false", "No changes proposed"])
    assert log.read_bytes() == after
    assert out.read_text().split() == ["changed=true", "changed=false"]


@test
def r4_formatting_and_line_endings_are_kept():
    for crlf in (False, True):
        d = tempdir()
        log = r4_log(d)
        old = log.read_text(encoding="utf-8")
        log.write_bytes((old.replace("\n", "\r\n") if crlf else old).encode())   # a Windows checkout may already have CRLF
        run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write")
        raw = log.read_bytes()
        assert raw.count(b"\r\n") == (raw.count(b"\n") if crlf else 0)
        new = raw.decode().replace("\r\n", "\n")
        kept = set(new.split("\n"))
        # Only last_verified, and lines that gained a trailing comma, may differ.
        lost = [l for l in old.split("\n") if l not in kept and l + "," not in kept and "last_verified" not in l]
        assert not lost, lost
        assert '  {"date": "2026-12-01", "name": "One-line entry"' in new


@test
def r4_real_log_stays_valid_and_needs_no_december_additions():
    d = tempdir()
    log = d / "real.json"
    shutil.copy(ROOT / "data" / "google-updates.json", log)
    run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write", expect_not=["Proposed new entries"])
    for u in json.loads(log.read_text(encoding="utf-8"))["updates"]:
        assert datetime.date.fromisoformat(u.get("end_date", u["date"])) >= datetime.date.fromisoformat(u["date"]), u


@test
def r4_preannounced_then_started_then_complete():
    d = tempdir()
    log = r4_log(d)
    r4_run(d, [r4_incident([PRE])], log, "--write")
    name = "March 2027 core update"
    assert r4_entries(log)[name]["status"] == "preannounced"
    go = ("Released the March 2027 core update on March 9, 2027. It may take 3 weeks.", "2027-03-11T17:00:00+00:00")
    r4_run(d, [r4_incident([PRE, go])], log, "--write")
    e = r4_entries(log)[name]
    assert (e["status"], e["started_at"], e["date"]) == ("rolling_out", "2027-03-09", "2027-03-09"), e
    done = ("The rollout was complete as of March 30, 2027.", "2027-03-30T17:00:00+00:00")
    r4_run(d, [r4_incident([PRE, go, done], end="2027-03-30T17:00:00+00:00")], log, "--write", expect=["notes may be out of date"], expect_not=["Conflicts"])
    e = r4_entries(log)[name]
    assert (e["status"], e["end_date"], e["completed_at"]) == ("complete", "2027-03-30", "2027-03-30T17:00:00+00:00"), e


@test
def r4_unclear_start_is_left_blank():
    d = tempdir()
    log = r4_log(d)
    vague = ("Released the March 2027 core update. It may take 3 weeks.", "2027-03-11T17:00:00+00:00")
    r4_run(d, [r4_incident([PRE, vague])], log, "--write", expect=["start is unclear"])
    e = r4_entries(log)["March 2027 core update"]
    assert "started_at" not in e and e["status"] == "rolling_out" and "not clear" in e["notes"], e


@test
def r4_conflicts_are_reported_not_applied():
    d = tempdir()
    log = r4_log(d)
    inc = json.loads(FEED.read_text(encoding="utf-8"))
    nov = next(i for i in inc if i["external_desc"] == "November 2026 core update")
    nov["external_desc"] = "Renamed core update"
    nov["end"] = "2026-11-30T10:00:00+00:00"
    nov["updates"] = [{"text": "The rollout was complete as of November 30, 2026.", "when": nov["end"]}]
    r4_run(d, [nov], log, "--write", expect=["Conflicts (not applied", "end_date: log has `2026-11-24`", "Renamed core update"])
    e = r4_entries(log)["November 2026 core update"]
    assert e["end_date"] == "2026-11-24"


@test
def r4_hostile_feed_text_is_neutralised():
    d = tempdir()
    log = r4_log(d)
    evil = 'core <img src=x> @octocat [x](http://bad.example) `$(id)` ${{ secrets.X }}\n::set-output "}]\x1b\u202e' + "A" * 500
    bad_uri = r4_incident([PRE], name="Sneaky core update", id="zzzzzzzz1111")
    bad_uri["uri"] = "https://status.search.google.com.bad.example/incidents/zzzzzzzz1111"
    path = r4_incident([PRE], name="Traversal core update")
    path["uri"] = "incidents/../../x"
    summary = d / "pr.md"
    r4_run(d, [r4_incident([(PRE[0] + " @octocat <script>", PRE[1])], name=evil), bad_uri, path], log,
           "--write", "--summary", summary, expect=["2 feed item(s) skipped"])
    added = list(r4_entries(log).values())[-1]
    assert len(added["name"]) <= 80 and added["source"] == SRC + "abcDEF1234567890", added
    text = summary.read_text(encoding="utf-8") + log.read_text(encoding="utf-8")
    for s in ("<img", "<script", "@octocat", "](", "${{", "::set-output", "\x1b", "\u202e", "Sneaky"):
        assert s not in text, s


@test
def r4_other_services_and_known_names_are_not_added():
    d = tempdir()
    log = r4_log(d, [{"date": "2026-12-20", "name": "April 2027 spam update", "kind": "spam",
                      "source": "https://status.search.google.com/products/x/history"}])
    before = log.read_bytes()
    post = [("Released the April 2027 spam update, which applies globally.", "2027-04-01T17:00:00+00:00")]
    r4_run(d, [r4_incident([("Serving has a problem.", PRE[1])], name="Serving issue", id="serving111", service="Serving"),
               r4_incident([PRE], name="Something odd", id="mystery111", service="Teleporting"),
               r4_incident([PRE], name="Reviews thing", id="reviews111"),
               r4_incident(post, name="April 2027 spam update", id="april11111"),
               r4_incident(post, name="Old core update", id="ancient111", begin="2020-01-01T00:00:00+00:00")],
           log, "--write", expect=["service is Serving", "service is Teleporting", "unknown kind", "without this incident id", "changed: false"])
    assert log.read_bytes() == before


@test
def r4_bad_feed_exits_2_and_bad_data_exits_1():
    d = tempdir()
    log = r4_log(d)
    before = log.read_bytes()
    for i, body in enumerate(("{oops", "{}", "[]", '[null, 3, {"uri": 5}]', '[{"id": "x"}]', "[" * 100000)):
        f = d / f"bad{i}.json"
        f.write_text(body, encoding="utf-8")
        run_script("updates_fetch.py", "--feed", f, "--data", log, "--write", rc=2, expect=["error:"], expect_not=["Traceback"])
    run_script("updates_fetch.py", "--feed", d / "missing.json", "--data", log, rc=2, expect=["error:"])
    run_script("updates_fetch.py", "--feed", "http://127.0.0.1:1/incidents.json", "--data", log, rc=2, expect=["cannot fetch"])
    assert log.read_bytes() == before
    for body in ("{oops", "[]", '{"updates": []}', '{"updates": [1]}'):
        log.write_text(body, encoding="utf-8")
        run_script("updates_fetch.py", "--feed", FEED, "--data", log, "--write", rc=1, expect=["error:"], expect_not=["Traceback"])
        assert log.read_text(encoding="utf-8") == body


@test
def r4_missing_and_odd_fields_do_not_crash():
    d = tempdir()
    log = r4_log(d)
    odd = r4_incident([PRE], name="Odd core update", id="oddoddodd1", end="not a time")
    odd["updates"] = [None, {"text": None, "when": 5}, {}]
    r4_run(d, [odd, {"uri": "incidents/nobegin111", "external_desc": "x"}], log, "--write", expect=["changed: true"])
    e = r4_entries(log)["Odd core update"]
    assert "status" not in e and "started_at" not in e and e["date"] == "2027-03-01", e
    bad = ("Released the March 2027 core update on February 30, 2027.", "2027-03-11T17:00:00+00:00")
    r4_run(d, [r4_incident([bad])], log, "--write", expect=["start is unclear"])


@test
def r4_workflow_is_narrow():
    text = (ROOT / ".github" / "workflows" / "google-updates.yml").read_text(encoding="utf-8")
    perms = text.split("\npermissions:\n")[1].split("\n\n")[0].split("\n")
    assert [p.strip() for p in perms] == ["contents: write", "pull-requests: write"], perms
    assert "workflow_dispatch" in text and "cron:" in text and "gh pr merge" not in text
    uses = [l.split("uses:")[1].strip() for l in text.split("\n") if "uses:" in l]
    ci = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    assert uses and all(f"uses: {u}" in ci for u in uses), uses
