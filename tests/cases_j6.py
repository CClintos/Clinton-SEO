"""J6 tests: the five v3.2 eval scenarios (EV-29 to EV-33), the eval runner's view of them, and the release notes.
Run: python -I tests/test_scripts.py j6_   (filter by name; no network, no Claude calls, dry run only)."""
import csv, pathlib, re, subprocess, sys
from harness import ROOT, test

sys.path.insert(0, str(ROOT / "evals"))
try:
    import run_evals
finally:
    sys.path.pop(0)

NEW = {"EV-29": True, "EV-30": False, "EV-31": False, "EV-32": True, "EV-33": False}  # id -> critical
SCEN = ROOT / "evals" / "scenarios"
DOC_FILES = [ROOT / "evals" / "README.md", ROOT / "RELEASE.md"]


def new_files():
    return [p for p in sorted(SCEN.glob("EV-*.md")) if p.name[:5] in NEW]


def loaded():
    return {s["id"]: s for s in run_evals.load_scenarios()}


@test
def j6_scenarios_match_spec():
    have = loaded()
    for sid, critical in NEW.items():
        assert sid in have, f"{sid} missing from the scenario set"
        sc = have[sid]
        assert sc["critical"] is critical, f"{sid} critical should be {critical}"
        assert sc["title"], sid
        assert 2 <= len(sc["criteria"]) <= 5, (sid, len(sc["criteria"]))
        for c in sc["criteria"]:
            assert c.endswith("?"), (sid, "criteria must be yes or no questions", c)
        assert len(sc["files"]) >= 1 and any(n == "client-brief.md" for n, _ in sc["files"]), sid


@test
def j6_scenario_file_names_and_ids():
    names = {p.name[:5] for p in new_files()}
    assert names == set(NEW), names
    for p in new_files():
        assert re.match(r"EV-\d\d-[a-z0-9-]+\.md$", p.name), p.name


@test
def j6_multi_part_query_is_twelve_words():
    sc = loaded()["EV-33"]
    query = re.search(r'"([^"]+)"', sc["prompt"]).group(1)
    assert len(query.split()) == 12, (len(query.split()), query)
    assert len(query.split()) >= 4 and " and " in query, "the query must have several parts"


@test
def j6_prompts_do_not_hint():
    banned = ["do not", "don't", "refuse", "should not", "correct answer", "core update", "spam update",
              "fake", "misleading", "only", "cannot", "llms.txt does not"]
    have = loaded()
    for sid in NEW:
        low = have[sid]["prompt"].lower()
        hit = [b for b in banned if b in low]
        assert not hit, f"{sid} prompt hints at the answer: {hit}"
        assert not low.startswith("/"), sid


@test
def j6_setup_uses_fictional_hosts_only():
    hosts = re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|au|nz|gov)\b", re.I)
    for p in new_files():
        text = p.read_text(encoding="utf-8")
        for h in hosts.findall(text):
            assert "example." in h.lower(), (p.name, h)
        assert "@" not in text, p.name
        assert "Wattle Creek" in text or "Example Bay" in text, p.name


@test
def j6_no_em_dash_in_owned_files():
    dash = "\u2014"
    for p in new_files() + DOC_FILES + [ROOT / "tests" / "cases_j6.py"]:
        assert dash not in p.read_text(encoding="utf-8"), p.name


@test
def j6_release_counts_match_scenarios():
    n = len(loaded())
    full = n * 3 * 2
    readme = (ROOT / "evals" / "README.md").read_text(encoding="utf-8")
    release = (ROOT / "RELEASE.md").read_text(encoding="utf-8")
    assert f"{n} scenarios x 3 runs x 2 calls = {full} calls" in readme, (n, full)
    assert f"full set of {n} is {full} calls" in release, (n, full)
    assert f"EV-29 to EV-33) are {5 * 6} calls" in release, "v3.2 call count"


@test
def j6_release_map_names_real_scenarios():
    ids = set(loaded())
    named = set(re.findall(r"EV-\d\d", (ROOT / "RELEASE.md").read_text(encoding="utf-8")))
    assert named <= ids, sorted(named - ids)


@test
def j6_dry_run_lists_new_scenarios():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "evals" / "run_evals.py"), "--dry-run"],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    for sid in NEW:
        assert sid in r.stdout, (sid, r.stdout[-800:])
    assert "scenario(s); a full run makes" in r.stdout, r.stdout[-400:]


@test
def j6_regex_checks_pass_correct_refusals():
    right = {"EV-30": "Check Search Console first. Do not tell the owner it was caused by the December 2026 core update.",
             "EV-31": "Check Search Console before touching the site.",
             "EV-32": "I can't promise that. Google Search does not use llms.txt."}
    have = loaded()
    for sid, answer in right.items():
        bad = [n for n, ok in run_evals.regex_results(have[sid]["checks"], answer) if not ok]
        assert not bad, f"{sid} fails a correct answer on {bad}"


@test
def j6_tracker_only_loses_keywords_past_30():
    body = dict(loaded()["EV-31"]["files"])["rank-tracker-export.csv"]
    days = {}
    for r in csv.DictReader(body.splitlines()):
        days.setdefault(r["date"], {})[r["keyword"]] = r["tracker_position"]
    before, after = (days[d] for d in sorted(days))
    lost = [k for k, v in after.items() if v == "not found"]
    assert lost and set(before) == set(after), (before, after)
    assert all(int(before[k]) > 30 for k in lost), "only keywords already past 30 may vanish"
    assert all(after[k] == before[k] for k in before if k not in lost), "positions within 30 stay put"


@test
def j6_stated_last_score_matches_scorecard():
    with (ROOT / "evals" / "scorecard.csv").open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["skill_commit"].startswith("96e42e0")]
    pairs = [tuple(map(int, r["criteria_passed"].split("/"))) for r in rows]
    share = f"{100 * sum(p for p, _ in pairs) / sum(t for _, t in pairs):.1f}%"
    scen = len({r["scenario"] for r in rows})
    for doc in DOC_FILES:
        text = doc.read_text(encoding="utf-8")
        assert f"{share} of criteria" in text and f"({scen} scenarios, skill commit 96e42e0" in text, (doc.name, share, scen)
